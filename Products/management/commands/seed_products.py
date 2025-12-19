from django.core.management.base import BaseCommand
from django.conf import settings
from Products.models import Category, Product
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import random
import os
import re


class Command(BaseCommand):
    def handle(self, *args, **kwargs):
        media_dir = Path(settings.MEDIA_ROOT) / "products"
        media_dir.mkdir(parents=True, exist_ok=True)

        data = {
            "Fruits": [
                "Apple", "Banana", "Mango", "Orange", "Grapes", "Pineapple", "Strawberry", "Blueberry", "Kiwi", "Watermelon",
                "Papaya", "Pomegranate", "Pear", "Peach", "Plum", "Cherry", "Guava", "Lemon", "Coconut", "Muskmelon",
            ],
            "Vegetables": [
                "Tomato", "Potato", "Onion", "Carrot", "Cucumber", "Lettuce", "Spinach", "Broccoli", "Cauliflower", "Capsicum",
                "Peas", "Corn", "Beetroot", "Ginger", "Garlic", "Eggplant", "Okra", "Cabbage", "Zucchini", "Pumpkin",
            ],
            "Dairy": [
                "Whole Milk", "Skim Milk", "Paneer", "Yogurt", "Butter", "Ghee", "Cheddar Cheese", "Mozzarella Cheese", "Cream", "Buttermilk",
                "Lassi", "Whey", "Cottage Cheese", "Sour Cream", "Milk Powder", "Condensed Milk", "Evaporated Milk", "Kefir", "Probiotic Yogurt", "Ricotta",
            ],
            "Bakery": [
                "White Bread", "Whole Wheat Bread", "Multigrain Bread", "Burger Buns", "Croissant", "Chocolate Muffin", "Blueberry Muffin", "Glazed Donut", "Chocolate Donut", "Plain Bagel",
                "Sesame Bagel", "Garlic Bread", "Rusk", "Chocolate Chip Cookie", "Oatmeal Cookie", "Vanilla Cupcake", "Chocolate Cupcake", "Brownie", "Veg Puff", "Tortilla Wrap",
            ],
            "Snacks": [
                "Salted Chips", "Masala Chips", "Nachos", "Butter Popcorn", "Caramel Popcorn", "Pretzels", "Salted Crackers", "Wheat Crackers", "Namkeen Mixture", "Sev",
                "Marie Biscuits", "Digestive Biscuits", "Energy Bar", "Chocolate Bar", "Granola Mix", "Almonds", "Cashews", "Trail Mix", "Cup Noodles", "Instant Soup",
            ],
        }

        colors = {
            "Fruits": (231, 76, 60),
            "Vegetables": (39, 174, 96),
            "Dairy": (52, 152, 219),
            "Bakery": (243, 156, 18),
            "Snacks": (155, 89, 182),
        }

        def slugify(s):
            s = s.lower()
            s = re.sub(r"[^a-z0-9]+", "_", s).strip("_")
            return s

        def price_for(cat):
            if cat == "Fruits":
                return round(random.uniform(50, 250), 2)
            if cat == "Vegetables":
                return round(random.uniform(20, 120), 2)
            if cat == "Dairy":
                return round(random.uniform(30, 300), 2)
            if cat == "Bakery":
                return round(random.uniform(20, 200), 2)
            return round(random.uniform(20, 250), 2)

        def description_for(cat, name):
            if cat in ("Fruits", "Vegetables"):
                return f"Fresh {name}, sourced daily. Ideal for home cooking and healthy meals."
            if cat == "Dairy":
                return f"Premium {name}. Rich and creamy, perfect for everyday use."
            if cat == "Bakery":
                return f"Artisanal {name}, baked to perfection. Tastes great any time."
            return f"Tasty {name} to satisfy cravings. Great for snacking."

        def make_image(text, color, filename):
            size = 800
            img = Image.new("RGB", (size, size), color)
            draw = ImageDraw.Draw(img)
            font = ImageFont.load_default()
            text = text[:20]
            bbox = draw.textbbox((0, 0), text, font=font)
            tw = bbox[2] - bbox[0]
            th = bbox[3] - bbox[1]
            draw.text(((size - tw) / 2, (size - th) / 2), text, fill=(255, 255, 255), font=font)
            path = media_dir / filename
            img.save(path, "JPEG", quality=85, optimize=True)
            return f"products/{filename}"

        for cat_name, items in data.items():
            cat, _ = Category.objects.get_or_create(name=cat_name)
            for item in items:
                rel = f"{slugify(cat_name)}_{slugify(item)}.jpg"
                img_rel = make_image(item, colors[cat_name], rel)
                obj, created = Product.objects.get_or_create(
                    category=cat,
                    name=item,
                    defaults={
                        "description": description_for(cat_name, item),
                        "price": price_for(cat_name),
                        "stock_quantity": random.randint(10, 100),
                        "is_available": True,
                        "product_image": img_rel,
                    },
                )
                if not created:
                    obj.description = description_for(cat_name, item)
                    obj.price = price_for(cat_name)
                    obj.stock_quantity = random.randint(10, 100)
                    if not obj.product_image:
                        obj.product_image = img_rel
                    obj.is_available = True
                    obj.save()
