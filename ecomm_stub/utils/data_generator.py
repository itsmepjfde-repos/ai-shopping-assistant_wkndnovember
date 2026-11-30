import json
import random
from pathlib import Path
from typing import Any

SEED = 2026
DATA_DIR = Path(__file__).resolve().parents[1] / "data"

CATEGORIES = ["Fashion", "Gifts", "Laptops", "Sports", "Home Appliances"]
BRANDS = ["DenimCo", "UrbanStyle", "Giftora", "Aurelle", "TechNova", "PeakFit", "HomeEase"]

PRODUCT_TEMPLATES: list[dict[str, Any]] = [
    {"name": "Classic Black Slim Jeans", "category": "Fashion", "brand": "DenimCo", "description": "Slim-fit black jeans with stretch denim and a clean everyday finish.", "tags": ["jeans", "black jeans", "denim", "pants"], "color": "Black", "quality": "Premium", "performance": "Comfort stretch", "occasion": "Casual", "gender": "Men"},
    {"name": "Women Black High-Rise Jeans", "category": "Fashion", "brand": "UrbanStyle", "description": "High-rise black jeans with soft, durable denim for everyday wear.", "tags": ["jeans", "black jeans", "women jeans", "denim"], "color": "Black", "quality": "Good", "performance": "Soft stretch", "occasion": "Casual", "gender": "Women"},
    {"name": "Blue Straight-Fit Jeans", "category": "Fashion", "brand": "DenimCo", "description": "Classic straight-fit blue jeans made for daily comfort.", "tags": ["jeans", "blue jeans", "denim", "pants"], "color": "Blue", "quality": "Good", "performance": "Regular comfort", "occasion": "Casual", "gender": "Unisex"},
    {"name": "Women Distressed Skinny Jeans", "category": "Fashion", "brand": "UrbanStyle", "description": "Stretch skinny jeans with a stylish distressed finish.", "tags": ["jeans", "skinny jeans", "distressed", "denim"], "color": "Light Blue", "quality": "Good", "performance": "Flexible fit", "occasion": "Party", "gender": "Women"},
    {"name": "Men Relaxed-Taper Jeans", "category": "Fashion", "brand": "DenimCo", "description": "Relaxed-taper jeans in a versatile dark wash.", "tags": ["jeans", "men jeans", "relaxed", "denim"], "color": "Dark Blue", "quality": "Premium", "performance": "All-day comfort", "occasion": "Casual", "gender": "Men"},
    {"name": "Black Ankle-Length Jeans", "category": "Fashion", "brand": "UrbanStyle", "description": "Modern ankle-length black jeans with a tailored silhouette.", "tags": ["jeans", "black jeans", "ankle", "denim"], "color": "Black", "quality": "Premium", "performance": "Shape retention", "occasion": "Work", "gender": "Women"},
    {"name": "Men Grey Denim Jeans", "category": "Fashion", "brand": "DenimCo", "description": "Grey denim jeans with reinforced seams and comfortable stretch.", "tags": ["jeans", "grey jeans", "denim", "pants"], "color": "Grey", "quality": "Good", "performance": "Durable comfort", "occasion": "Casual", "gender": "Men"},
    {"name": "Women Wide-Leg Jeans", "category": "Fashion", "brand": "UrbanStyle", "description": "Wide-leg jeans with a soft premium feel and relaxed drape.", "tags": ["jeans", "wide leg", "women jeans", "denim"], "color": "Off White", "quality": "Premium", "performance": "Comfort drape", "occasion": "Party", "gender": "Women"},
    {"name": "Birthday Jewellery Gift Box", "category": "Gifts", "brand": "Aurelle", "description": "Elegant jewellery gift set presented in premium birthday packaging.", "tags": ["birthday gift", "girlfriend", "jewellery", "gift"], "color": "Rose Gold", "quality": "Premium", "performance": "Ready-to-gift presentation", "occasion": "Birthday", "gender": "Women"},
    {"name": "Luxury Skincare Gift Hamper", "category": "Gifts", "brand": "Giftora", "description": "A curated skincare hamper suitable for birthdays and celebrations.", "tags": ["gift", "birthday", "skincare", "girlfriend"], "color": "Pink", "quality": "Premium", "performance": "Complete skincare set", "occasion": "Birthday", "gender": "Women"},
    {"name": "Designer Handbag", "category": "Gifts", "brand": "Aurelle", "description": "A stylish everyday handbag with organised compartments.", "tags": ["handbag", "gift", "girlfriend", "birthday"], "color": "Wine", "quality": "Premium", "performance": "Organised storage", "occasion": "Birthday", "gender": "Women"},
    {"name": "Perfume Gift Set", "category": "Gifts", "brand": "Giftora", "description": "A refined perfume gift set in celebratory packaging.", "tags": ["perfume", "gift", "birthday", "girlfriend"], "color": "Gold", "quality": "Premium", "performance": "Long-lasting fragrance", "occasion": "Birthday", "gender": "Women"},
    {"name": "Personalised Memory Journal", "category": "Gifts", "brand": "Giftora", "description": "A customisable memory journal for a thoughtful birthday gift.", "tags": ["personalised", "journal", "gift", "birthday"], "color": "Blue", "quality": "Good", "performance": "Customisable pages", "occasion": "Birthday", "gender": "Unisex"},
    {"name": "Rose Gift Bouquet Box", "category": "Gifts", "brand": "Aurelle", "description": "Preserved rose bouquet presented in an elegant keepsake box.", "tags": ["flowers", "gift", "girlfriend", "birthday"], "color": "Red", "quality": "Premium", "performance": "Long-lasting display", "occasion": "Birthday", "gender": "Women"},
    {"name": "Spa Wellness Gift Set", "category": "Gifts", "brand": "Giftora", "description": "A relaxing self-care gift set with bath and spa essentials.", "tags": ["spa", "wellness", "gift", "girlfriend"], "color": "Lavender", "quality": "Premium", "performance": "Relaxation essentials", "occasion": "Birthday", "gender": "Women"},
    {"name": "Personalised Desk Organiser", "category": "Gifts", "brand": "Giftora", "description": "A personalised desk organiser for practical gifting.", "tags": ["personalised", "desk", "gift", "birthday"], "color": "Brown", "quality": "Good", "performance": "Desk organisation", "occasion": "Birthday", "gender": "Unisex"},
    {"name": "Tech Nova Work Laptop", "category": "Laptops", "brand": "TechNova", "description": "High-performance laptop for personal work, coding, and everyday productivity.", "tags": ["laptop", "computer", "work", "performance"], "color": "Silver", "quality": "Premium", "performance": "Optimal", "occasion": "Personal work", "gender": "Unisex"},
    {"name": "UrbanEdge Lightweight Laptop", "category": "Laptops", "brand": "UrbanStyle", "description": "Lightweight productivity laptop with balanced performance and battery life.", "tags": ["laptop", "computer", "lightweight", "work"], "color": "Silver", "quality": "Good", "performance": "High", "occasion": "Personal work", "gender": "Unisex"},
    {"name": "TechNova Gaming Laptop", "category": "Laptops", "brand": "TechNova", "description": "Gaming and creative laptop designed for demanding applications.", "tags": ["laptop", "gaming", "computer", "performance"], "color": "Black", "quality": "Premium", "performance": "High", "occasion": "Gaming and work", "gender": "Unisex"},
    {"name": "ProBook 14 Laptop", "category": "Laptops", "brand": "DenimCo", "description": "Compact 14-inch laptop for regular office and personal work.", "tags": ["laptop", "office", "computer", "work"], "color": "Grey", "quality": "Good", "performance": "Optimal", "occasion": "Personal work", "gender": "Unisex"},
    {"name": "Creator Laptop 16", "category": "Laptops", "brand": "TechNova", "description": "Large-screen laptop for development, editing, and creative work.", "tags": ["laptop", "creator", "computer", "performance"], "color": "Black", "quality": "Premium", "performance": "Optimal", "occasion": "Professional work", "gender": "Unisex"},
    {"name": "Portable Student Laptop", "category": "Laptops", "brand": "UrbanStyle", "description": "Affordable portable laptop for study and everyday tasks.", "tags": ["laptop", "student", "computer", "portable"], "color": "Blue", "quality": "Good", "performance": "Balanced", "occasion": "Study", "gender": "Unisex"},
    {"name": "UltraSlim Business Laptop", "category": "Laptops", "brand": "TechNova", "description": "Ultra-slim laptop focused on efficient business and personal work.", "tags": ["laptop", "business", "computer", "slim"], "color": "Silver", "quality": "Premium", "performance": "Optimal", "occasion": "Professional work", "gender": "Unisex"},
    {"name": "Everyday Notebook Laptop", "category": "Laptops", "brand": "UrbanStyle", "description": "Reliable notebook laptop for browsing, documents, and calls.", "tags": ["laptop", "notebook", "computer", "everyday"], "color": "Charcoal", "quality": "Good", "performance": "Reliable", "occasion": "Personal work", "gender": "Unisex"},
    {"name": "Performance Laptop 15", "category": "Laptops", "brand": "TechNova", "description": "Fast 15-inch laptop for regular personal and professional workloads.", "tags": ["laptop", "performance", "computer", "work"], "color": "Silver", "quality": "Premium", "performance": "Optimal", "occasion": "Personal work", "gender": "Unisex"},
    {"name": "Compact Travel Laptop", "category": "Laptops", "brand": "UrbanStyle", "description": "Compact laptop with strong mobility for work and travel.", "tags": ["laptop", "travel", "computer", "portable"], "color": "Black", "quality": "Good", "performance": "High", "occasion": "Travel and work", "gender": "Unisex"},
    {"name": "Performance Running Shoes", "category": "Sports", "brand": "PeakFit", "description": "Lightweight running shoes with cushioned support.", "tags": ["running shoes", "sports shoes", "running", "footwear"], "color": "Black", "quality": "Premium", "performance": "High performance", "occasion": "Sports", "gender": "Unisex"},
    {"name": "Premium Yoga Mat", "category": "Sports", "brand": "PeakFit", "description": "Non-slip yoga mat with supportive cushioning.", "tags": ["yoga", "fitness", "sports", "mat"], "color": "Purple", "quality": "Premium", "performance": "Non-slip", "occasion": "Fitness", "gender": "Unisex"},
    {"name": "Air Fryer Deluxe", "category": "Home Appliances", "brand": "HomeEase", "description": "Compact air fryer for quick everyday meals.", "tags": ["air fryer", "kitchen", "appliance", "cooking"], "color": "Black", "quality": "Good", "performance": "Quick cooking", "occasion": "Daily use", "gender": "Unisex"},
    {"name": "Automatic Coffee Maker", "category": "Home Appliances", "brand": "HomeEase", "description": "Automatic coffee maker with simple one-touch controls.", "tags": ["coffee maker", "kitchen", "appliance", "coffee"], "color": "Silver", "quality": "Premium", "performance": "Automatic brewing", "occasion": "Daily use", "gender": "Unisex"},
]

POSITIVE_REVIEWS = [
    "Excellent quality and it works exactly as described.",
    "A great purchase; the build feels solid and reliable.",
    "Very impressed with the performance and value.",
]
NEUTRAL_REVIEWS = [
    "Decent product overall, though setup took some patience.",
    "Good for the price, but there is room for improvement.",
    "It performs adequately and arrived in good condition.",
]
NEGATIVE_REVIEWS = [
    "Disappointed by the quality; it did not meet expectations.",
    "The product works, but the experience could be much better.",
    "Too many issues for the price; I would compare alternatives.",
]


def write_json(name: str, value: Any) -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    with (DATA_DIR / name).open("w", encoding="utf-8") as file:
        json.dump(value, file, indent=2)


def generate() -> None:
    random.seed(SEED)
    products: list[dict[str, Any]] = []
    pricing: list[dict[str, Any]] = []
    inventory: list[dict[str, Any]] = []
    reviews: list[dict[str, Any]] = []

    for product_id, template in enumerate(PRODUCT_TEMPLATES, start=1):
        products.append(
            {
                "product_id": product_id,
                "name": template["name"],
                "description": template["description"],
                "category": template["category"],
                "brand": template["brand"],
                "tags": template["tags"],
                "color": template["color"],
                "quality": template["quality"],
                "performance": template["performance"],
                "occasion": template["occasion"],
                "gender": template["gender"],
            }
        )
        if template["category"] == "Fashion":
            price = round(random.uniform(2499.00, 2999.00), 2)
        elif template["category"] == "Gifts":
            price = round(random.uniform(799.00, 2999.00), 2)
        elif template["category"] == "Laptops":
            price = round(random.uniform(30000.00, 50000.00), 2)
        elif template["category"] == "Sports":
            price = round(random.uniform(1499.00, 4999.00), 2)
        else:
            price = round(random.uniform(2999.00, 8999.00), 2)
        discount = random.randint(0, 30)
        final_price = round(price * (1 - discount / 100), 2)
        pricing.append(
            {
                "product_id": product_id,
                "price": price,
                "discount_percent": discount,
                "final_price": final_price,
            }
        )
        stock = random.randint(0, 200)
        inventory.append(
            {
                "product_id": product_id,
                "stock_quantity": stock,
                "available": stock > 0,
            }
        )

        if template["category"] == "Laptops":
            rating_pattern = ((5, POSITIVE_REVIEWS), (5, POSITIVE_REVIEWS), (5, POSITIVE_REVIEWS))
        elif template["category"] in {"Fashion", "Gifts"}:
            rating_pattern = ((5, POSITIVE_REVIEWS), (4, POSITIVE_REVIEWS), (3, NEUTRAL_REVIEWS))
        else:
            rating_pattern = ((5, POSITIVE_REVIEWS), (4, POSITIVE_REVIEWS), (3, NEUTRAL_REVIEWS))

        mixed_reviews: list[dict[str, Any]] = []
        reviewer_index = 1
        for rating, text_pool in rating_pattern:
            for text_index in range(4):
                mixed_reviews.append({
                    "reviewer_name": f"Customer {reviewer_index}",
                    "rating": rating,
                    "review_text": text_pool[text_index % len(text_pool)],
                })
                reviewer_index += 1
        ratings = [review["rating"] for review in mixed_reviews]
        reviews.append(
            {
                "product_id": product_id,
                "average_rating": round(sum(ratings) / len(ratings), 2),
                "reviews": mixed_reviews[:10],
            }
        )

    synonyms = {
        "jeans": ["denim", "trousers", "pants"],
        "black jeans": ["black denim", "black pants", "black trousers"],
        "laptop": ["notebook", "computer", "pc"],
        "gift": ["present", "birthday gift", "surprise"],
        "girlfriend": ["her", "women", "birthday"],
        "running shoes": ["sports shoes", "running footwear", "trainers"],
    }

    write_json("products.json", products)
    write_json("pricing.json", pricing)
    write_json("inventory.json", inventory)
    write_json("reviews.json", reviews)
    write_json("synonyms.json", synonyms)


if __name__ == "__main__":
    generate()
    print("Mock data generated in", DATA_DIR)
