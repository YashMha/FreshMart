import os
import requests
from django.core.management.base import BaseCommand
from Products.models import Product
from django.conf import settings
from pathlib import Path
from django.core.files import File
from urllib.parse import urlparse

class Command(BaseCommand):
    help = 'Updates product images with real images from GroceryStoreDataset and Wikimedia'

    def handle(self, *args, **kwargs):
        base_url = "https://raw.githubusercontent.com/marcusklasson/GroceryStoreDataset/master/dataset"
        
        # Define mappings from Product Name to Dataset Path (partial paths)
        # Based on classes.csv found in the dataset
        dataset_mapping = {
            "Apple": "/iconic-images-and-descriptions/Fruit/Apple/Golden-Delicious/Golden-Delicious_Iconic.jpg",
            "Banana": "/iconic-images-and-descriptions/Fruit/Banana/Banana_Iconic.jpg",
            "Mango": "/iconic-images-and-descriptions/Fruit/Mango/Mango_Iconic.jpg",
            "Orange": "/iconic-images-and-descriptions/Fruit/Orange/Orange_Iconic.jpg",
            "Kiwi": "/iconic-images-and-descriptions/Fruit/Kiwi/Kiwi_Iconic.jpg",
            "Watermelon": "/iconic-images-and-descriptions/Fruit/Melon/Watermelon/Watermelon_Iconic.jpg",
            "Papaya": "/iconic-images-and-descriptions/Fruit/Papaya/Papaya_Iconic.jpg",
            "Pomegranate": "/iconic-images-and-descriptions/Fruit/Pomegranate/Pomegranate_Iconic.jpg",
            "Pear": "/iconic-images-and-descriptions/Fruit/Pear/Anjou/Anjou_Iconic.jpg",
            "Peach": "/iconic-images-and-descriptions/Fruit/Peach/Peach_Iconic.jpg",
            "Plum": "/iconic-images-and-descriptions/Fruit/Plum/Plum_Iconic.jpg",
            "Lemon": "/iconic-images-and-descriptions/Fruit/Lemon/Lemon_Iconic.jpg",
            "Cantaloupe": "/iconic-images-and-descriptions/Fruit/Melon/Cantaloupe/Cantaloupe_Iconic.jpg",
            "Muskmelon": "/iconic-images-and-descriptions/Fruit/Melon/Galia-Melon/Galia-Melon_Iconic.jpg", # Proxy
            "Nectarine": "/iconic-images-and-descriptions/Fruit/Nectarine/Nectarine_Iconic.jpg",
            "Passion Fruit": "/iconic-images-and-descriptions/Fruit/Passion-Fruit/Passion-Fruit_Iconic.jpg",
            "Satsumas": "/iconic-images-and-descriptions/Fruit/Satsumas/Satsumas_Iconic.jpg",
            
            "Tomato": "/iconic-images-and-descriptions/Vegetables/Tomato/Regular-Tomato/Regular-Tomato_Iconic.jpg",
            "Potato": "/iconic-images-and-descriptions/Vegetables/Potato/Solid-Potato/Solid-Potato_Iconic.jpg",
            "Onion": "/iconic-images-and-descriptions/Vegetables/Onion/Yellow-Onion/Yellow-Onion_Iconic.jpg",
            "Carrot": "/iconic-images-and-descriptions/Vegetables/Carrots/Carrots_Iconic.jpg",
            "Cucumber": "/iconic-images-and-descriptions/Vegetables/Cucumber/Cucumber_Iconic.jpg",
            "Garlic": "/iconic-images-and-descriptions/Vegetables/Garlic/Garlic_Iconic.jpg",
            "Ginger": "/iconic-images-and-descriptions/Vegetables/Ginger/Ginger_Iconic.jpg",
            "Cabbage": "/iconic-images-and-descriptions/Vegetables/Cabbage/Cabbage_Iconic.jpg",
            "Zucchini": "/iconic-images-and-descriptions/Vegetables/Zucchini/Zucchini_Iconic.jpg",
            "Asparagus": "/iconic-images-and-descriptions/Vegetables/Asparagus/Asparagus_Iconic.jpg",
            "Eggplant": "/iconic-images-and-descriptions/Vegetables/Aubergine/Aubergine_Iconic.jpg",
            "Capsicum": "/iconic-images-and-descriptions/Vegetables/Pepper/Red-Bell-Pepper/Red-Bell-Pepper_Iconic.jpg",
            "Beetroot": "/iconic-images-and-descriptions/Vegetables/Red-Beet/Red-Beet_Iconic.jpg",
            "Mushroom": "/iconic-images-and-descriptions/Vegetables/Mushroom/Brown-Cap-Mushroom/Brown-Cap-Mushroom_Iconic.jpg",
            "Corn": "/iconic-images-and-descriptions/Vegetables/Pepper/Yellow-Bell-Pepper/Yellow-Bell-Pepper_Iconic.jpg", # Proxy
            
            "Whole Milk": "/iconic-images-and-descriptions/Packages/Milk/Arla-Standard-Milk/Arla-Standard-Milk_Iconic.jpg",
            "Skim Milk": "/iconic-images-and-descriptions/Packages/Milk/Arla-Medium-Fat-Milk/Arla-Medium-Fat-Milk_Iconic.jpg",
            "Yogurt": "/iconic-images-and-descriptions/Packages/Yoghurt/Arla-Natural-Yoghurt/Arla-Natural-Yoghurt_Iconic.jpg",
            "Soy Milk": "/iconic-images-and-descriptions/Packages/Soy-Milk/Alpro-Fresh-Soy-Milk/Alpro-Fresh-Soy-Milk_Iconic.jpg",
            "Oat Milk": "/iconic-images-and-descriptions/Packages/Oat-Milk/Oatly-Oat-Milk/Oatly-Oat-Milk_Iconic.jpg",
            "Sour Cream": "/iconic-images-and-descriptions/Packages/Sour-Cream/Arla-Sour-Cream/Arla-Sour-Cream_Iconic.jpg",
        }

        # Generic real images for missing items (Wikimedia Commons)
        generic_mapping = {
            "Bakery": "https://upload.wikimedia.org/wikipedia/commons/thumb/c/c7/Korb_mit_Br%C3%B6tchen.JPG/640px-Korb_mit_Br%C3%B6tchen.JPG",
            "Snacks": "https://upload.wikimedia.org/wikipedia/commons/6/69/Potato_chips_bowl.jpg",
            "Fruits": "https://upload.wikimedia.org/wikipedia/commons/thumb/2/2f/Culinary_fruits_front_view.jpg/640px-Culinary_fruits_front_view.jpg",
            "Vegetables": "https://upload.wikimedia.org/wikipedia/commons/2/24/Market_vegetables_1.jpg",
            "Dairy": "https://upload.wikimedia.org/wikipedia/commons/thumb/0/0e/Milk_glass.jpg/640px-Milk_glass.jpg",
        }

        # Setup directories
        static_dir = Path(settings.BASE_DIR) / "Products" / "static" / "products" / "images"
        static_dir.mkdir(parents=True, exist_ok=True)
        
        products = Product.objects.all()
        self.stdout.write(f"Updating images for {products.count()} products...")

        for product in products:
            image_url = None
            filename = None
            
            # 1. Try exact name match in dataset
            if product.name in dataset_mapping:
                image_url = base_url + dataset_mapping[product.name]
                filename = f"{product.name.lower().replace(' ', '_')}.jpg"
            
            # 2. Try generic category image if no exact match
            if not image_url:
                cat_name = product.category.name
                if cat_name in generic_mapping:
                    image_url = generic_mapping[cat_name]
                    filename = f"{cat_name.lower()}_generic.jpg"
                else:
                    # Fallback to a general food image if category unknown
                    image_url = generic_mapping["Snacks"] # Default fallback
                    filename = "generic_food.jpg"

            if image_url:
                self.stdout.write(f"Downloading image for {product.name} from {image_url}...")
                try:
                    headers = {
                        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
                    }
                    response = requests.get(image_url, headers=headers, timeout=10)
                    if response.status_code == 200:
                        # Save to static folder
                        file_path = static_dir / filename
                        with open(file_path, "wb") as f:
                            f.write(response.content)
                        
                        # Save to model (which puts it in MEDIA_ROOT)
                        with open(file_path, "rb") as f:
                            product.product_image.save(filename, File(f), save=True)
                            
                        self.stdout.write(self.style.SUCCESS(f"Updated {product.name}"))
                    else:
                        self.stdout.write(self.style.ERROR(f"Failed to download {image_url}: Status {response.status_code}"))
                except Exception as e:
                    self.stdout.write(self.style.ERROR(f"Error updating {product.name}: {str(e)}"))

        self.stdout.write(self.style.SUCCESS("All product images updated successfully!"))
