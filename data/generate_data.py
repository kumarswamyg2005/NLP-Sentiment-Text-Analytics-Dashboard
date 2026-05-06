"""Generate 1000 realistic synthetic electronics product reviews."""
import random
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from pathlib import Path

random.seed(42)
np.random.seed(42)

PRODUCTS = [
    {"id": "B001", "name": "iPhone 15 Pro", "brand": "Apple", "category": "Smartphone"},
    {"id": "B002", "name": "Samsung Galaxy S24 Ultra", "brand": "Samsung", "category": "Smartphone"},
    {"id": "B003", "name": "Google Pixel 8 Pro", "brand": "Google", "category": "Smartphone"},
    {"id": "B004", "name": "OnePlus 12", "brand": "OnePlus", "category": "Smartphone"},
    {"id": "B005", "name": "MacBook Pro 16-inch M3 Max", "brand": "Apple", "category": "Laptop"},
    {"id": "B006", "name": "Dell XPS 15", "brand": "Dell", "category": "Laptop"},
    {"id": "B007", "name": "Lenovo ThinkPad X1 Carbon Gen 11", "brand": "Lenovo", "category": "Laptop"},
    {"id": "B008", "name": "ASUS ROG Zephyrus G14", "brand": "ASUS", "category": "Laptop"},
    {"id": "B009", "name": "AirPods Pro 2nd Generation", "brand": "Apple", "category": "Earbuds"},
    {"id": "B010", "name": "Sony WF-1000XM5", "brand": "Sony", "category": "Earbuds"},
    {"id": "B011", "name": "Samsung Galaxy Buds2 Pro", "brand": "Samsung", "category": "Earbuds"},
    {"id": "B012", "name": "Jabra Elite 10", "brand": "Jabra", "category": "Earbuds"},
    {"id": "B013", "name": "Apple Watch Ultra 2", "brand": "Apple", "category": "Smartwatch"},
    {"id": "B014", "name": "Samsung Galaxy Watch 6 Classic", "brand": "Samsung", "category": "Smartwatch"},
    {"id": "B015", "name": "Garmin Fenix 7 Solar", "brand": "Garmin", "category": "Smartwatch"},
    {"id": "B016", "name": "iPad Pro 12.9-inch M2", "brand": "Apple", "category": "Tablet"},
    {"id": "B017", "name": "Microsoft Surface Pro 9", "brand": "Microsoft", "category": "Tablet"},
    {"id": "B018", "name": "Samsung Galaxy Tab S9 Ultra", "brand": "Samsung", "category": "Tablet"},
    {"id": "B019", "name": "Sony Alpha A7 IV", "brand": "Sony", "category": "Camera"},
    {"id": "B020", "name": "Canon EOS R6 Mark II", "brand": "Canon", "category": "Camera"},
    {"id": "B021", "name": "GoPro HERO12 Black", "brand": "GoPro", "category": "Camera"},
    {"id": "B022", "name": "Sony WH-1000XM5", "brand": "Sony", "category": "Headphones"},
    {"id": "B023", "name": "Bose QuietComfort 45", "brand": "Bose", "category": "Headphones"},
    {"id": "B024", "name": "Sennheiser Momentum 4 Wireless", "brand": "Sennheiser", "category": "Headphones"},
    {"id": "B025", "name": "Amazon Echo Dot 5th Gen", "brand": "Amazon", "category": "Smart Speaker"},
    {"id": "B026", "name": "Google Nest Audio", "brand": "Google", "category": "Smart Speaker"},
    {"id": "B027", "name": "PlayStation 5", "brand": "Sony", "category": "Gaming Console"},
    {"id": "B028", "name": "Nintendo Switch OLED", "brand": "Nintendo", "category": "Gaming Console"},
    {"id": "B029", "name": "Xbox Series X", "brand": "Microsoft", "category": "Gaming Console"},
    {"id": "B030", "name": "LG 27GN950-B 4K Monitor", "brand": "LG", "category": "Monitor"},
]

CATEGORY_FEATURES = {
    "Smartphone": {
        "positive": ["camera quality", "battery life", "display", "performance", "5G speed", "build quality"],
        "negative": ["battery drain", "heating issues", "camera performance", "software bugs", "price"],
    },
    "Laptop": {
        "positive": ["keyboard", "battery life", "display quality", "performance", "build quality", "trackpad"],
        "negative": ["fan noise", "thermal throttling", "battery life", "keyboard feel", "display brightness"],
    },
    "Earbuds": {
        "positive": ["noise cancellation", "sound quality", "fit and comfort", "battery life", "call quality"],
        "negative": ["connectivity issues", "fit", "sound quality", "battery drain", "touch controls"],
    },
    "Smartwatch": {
        "positive": ["health tracking", "battery life", "display", "design", "GPS accuracy", "fitness features"],
        "negative": ["battery life", "accuracy", "app ecosystem", "build quality", "charging speed"],
    },
    "Tablet": {
        "positive": ["display quality", "performance", "battery life", "stylus support", "portability"],
        "negative": ["software optimization", "price", "accessory cost", "app availability", "heating"],
    },
    "Camera": {
        "positive": ["image quality", "autofocus speed", "video capabilities", "ergonomics", "dynamic range"],
        "negative": ["battery life", "autofocus in low light", "video rolling shutter", "menu system", "weight"],
    },
    "Headphones": {
        "positive": ["sound quality", "noise cancellation", "comfort", "battery life", "build quality"],
        "negative": ["Bluetooth connectivity", "ear pad comfort", "noise cancellation quality", "bass", "price"],
    },
    "Smart Speaker": {
        "positive": ["sound quality", "voice recognition", "smart home integration", "setup", "bass"],
        "negative": ["privacy concerns", "sound at low volumes", "voice recognition accuracy", "app limitations"],
    },
    "Gaming Console": {
        "positive": ["game library", "graphics performance", "load times", "controller feel", "online features"],
        "negative": ["availability", "game library", "load times", "UI navigation", "storage space"],
    },
    "Monitor": {
        "positive": ["color accuracy", "refresh rate", "response time", "resolution", "panel uniformity"],
        "negative": ["backlight bleed", "stand quality", "color calibration", "connectivity options", "price"],
    },
}

LOCATIONS = [
    "New York", "San Francisco", "Chicago", "Los Angeles", "Austin", "Seattle",
    "Boston", "Denver", "Miami", "Portland", "London", "Toronto", "Sydney",
]

COMPETITOR_BRANDS = {
    "Apple": "Samsung", "Samsung": "Apple", "Sony": "Bose",
    "Bose": "Sony", "Dell": "Apple", "Google": "Apple",
    "Microsoft": "Apple", "Garmin": "Fitbit", "Nintendo": "Sony",
    "LG": "Samsung", "Canon": "Sony", "Lenovo": "Dell",
    "ASUS": "Lenovo", "Jabra": "Sony", "OnePlus": "Samsung",
    "GoPro": "DJI", "Sennheiser": "Sony", "Amazon": "Google",
}

DURATIONS = ["2 weeks", "a month", "3 months", "6 months", "a year"]

POSITIVE_TEMPLATES = [
    "I've been using the {product} for {duration} and it's absolutely phenomenal. The {feature1} is exceptional and the {feature2} blew me away. Upgrading from a {competitor_brand} device was the best decision I've made. Highly recommend to anyone looking for a premium experience.",
    "Just got my {product} delivered to {location} and I couldn't be happier! {brand} has really outdone themselves this time. The {feature1} is class-leading and {feature2} works flawlessly. Five stars without hesitation.",
    "The {product} is hands-down the best {category} I've ever owned. The {feature1} quality is incredible — better than any competitor I've tried including {competitor_brand}. Battery performance is outstanding and the overall experience is polished. {brand} nailed it.",
    "Outstanding product! The {product} arrived perfectly packaged and setup was a breeze. The {feature1} is unreal — crystal clear and responsive. The {feature2} lasts way longer than advertised. Perfect for my workflow here in {location}. Would buy again in a heartbeat.",
    "After extensive research, I chose the {product} over the {competitor_brand} alternative and I have zero regrets. The {feature1} outperforms everything in this price range and {feature2} is top-tier. {brand} customer support was also incredibly helpful when I had questions.",
    "This {product} is a game-changer. I was skeptical about the price but after {duration} of daily use, it's worth every penny. The {feature1} is simply the best I've experienced and the {feature2} keeps impressing me every day. Shipped fast to {location} too!",
    "Incredible upgrade from my old device. The {product} by {brand} has exceptional {feature1} and the {feature2} is second to none. My whole family in {location} has noticed the difference. Premium feel, premium performance. Can't recommend it enough.",
    "Five stars! The {product} exceeded every expectation I had. Bought it after reading reviews comparing it to {competitor_brand} and this wins in every category. The {feature1} is stellar and the {feature2} is perfectly optimized. {brand} really listened to customer feedback.",
    "Absolutely love my {product}! The {feature1} is everything the ads promised and more. I was gifted this in {location} and have been showing it off ever since. The {feature2} integration is seamless and the device runs buttery smooth after {duration} of heavy use.",
    "Best {category} purchase I've made in years. The {product} from {brand} delivers on all fronts — the {feature1} is crisp and accurate, and the {feature2} is remarkably efficient. Coming from {competitor_brand}, the improvement is night and day. Already recommended it to three friends.",
    "Wow, just wow. The {product} is a masterpiece of engineering. The {feature1} alone justifies the purchase. After {duration} of daily use in {location}, not a single complaint. {brand} has set a new standard for the industry with this one.",
    "I researched for weeks before buying the {product} and I'm so glad I did. The {feature1} outshines the competition and {feature2} is flawlessly executed. Arrived quickly and the unboxing experience itself was premium. {brand} delivers excellence as always.",
]

NEUTRAL_TEMPLATES = [
    "The {product} is a solid device overall. The {feature1} works as advertised and the {feature2} is acceptable for the price point. Nothing revolutionary but it gets the job done reliably. {brand} has made improvements over the previous generation, though there's still room to grow.",
    "Decent product, does what it says. The {product}'s {feature1} is good but not exceptional compared to {competitor_brand}. The {feature2} is middle-of-the-road — adequate for everyday tasks. Arrived in {location} on time and packaging was fine.",
    "Mixed feelings about the {product}. On the positive side, the {feature1} is genuinely impressive. However, the {feature2} leaves something to be desired for the price. After {duration} of use, it's a reliable device if you know what you're getting into.",
    "The {product} is a competent {category} that does most things well. {feature1} meets expectations, though {competitor_brand} has a slight edge in that department. The {feature2} is adequate. If you're on the fence, it's a safe pick but not exciting.",
    "Functional and reliable — that sums up the {product}. The {feature1} performs consistently and the {feature2} is usable, though not a standout feature. Ordered from {location} and arrived without issues. {brand} makes quality products but this model feels like an incremental update.",
    "Three stars for the {product}. There are things I like: the {feature1} is solid and the build quality feels premium. But the {feature2} disappointed me a bit compared to the marketing promises. Overall a fair product at this price tier.",
    "The {product} from {brand} has its strengths and weaknesses. The {feature1} is above average and I appreciate the attention to detail in the design. The {feature2} is functional but not a differentiator. A good option if you're already in the {brand} ecosystem.",
    "Average product with a premium price tag. The {product}'s {feature1} works fine for basic use cases and the {feature2} is acceptable. Been using it in {location} for {duration} and it hasn't failed me, but I expected more excitement from {brand}.",
]

NEGATIVE_TEMPLATES = [
    "Disappointed with the {product}. The {feature1} has been problematic since day one and {brand} support was unhelpful when I reached out. The {feature2} doesn't live up to the marketing claims. After {duration} I'm seriously considering switching back to {competitor_brand}.",
    "Worst {category} purchase in recent memory. The {product} overheats constantly and the {feature1} is unreliable at best. Paid a premium price for a below-average experience. My colleague in {location} had the same issues. Save your money and look at {competitor_brand} instead.",
    "I really wanted to love this product but the {product} let me down. The {feature1} failed after just {duration} of normal use. {brand}'s build quality has really declined. The {feature2} is a gimmick and the software is full of bugs. Returning this immediately.",
    "Do not buy the {product} if you value reliability. The {feature1} stopped working after 2 weeks and {brand} refused to honor the warranty. The {feature2} was always sluggish and the device runs hot. Spent a lot of money on what amounts to a frustrating experience.",
    "Huge letdown. The {product} marketed itself on {feature1} but the real-world performance is miles behind {competitor_brand}. The {feature2} is mediocre and the {category} runs into freezing issues daily. {brand} needs to do better. Not worth the premium price.",
    "Returning this {product} after {duration}. The {feature1} is inconsistent — works great sometimes, completely fails other times. The {feature2} drained power faster than my previous device. Customer support in {location} was a nightmare. {competitor_brand} handles this so much better.",
    "The {product} is a regression from the previous generation. {brand} removed useful features and the {feature1} actually got worse. The {feature2} has a noticeable lag that makes daily use frustrating. I'm switching to {competitor_brand} and never looking back.",
    "One star. The {product} arrived with defects right out of the box. The {feature1} flickered and the {feature2} was dead on arrival. {brand}'s quality control is clearly slipping. The replacement took weeks and had similar issues. Absolute disaster.",
    "After {duration} of use, the {product} developed serious {feature1} problems that {brand} blames on normal wear. The {feature2} was never as good as advertised. For this price, I expected far more. My friend in {location} had an identical experience. Avoid.",
    "Deeply frustrated with the {product}. The {feature1} makes a strange noise that {brand} tech support couldn't diagnose. The {feature2} has degraded significantly in just {duration}. Overpriced and underdelivered. The {competitor_brand} alternative is a far better value.",
    "The {product} is genuinely bad. Poor {feature1} performance, unreliable {feature2}, and software that crashes weekly. {brand} seems more focused on aesthetics than functionality. Paid top dollar for what feels like a budget device. Wish I'd read more reviews before purchasing.",
]


def pick_features(category, sentiment_type):
    features = CATEGORY_FEATURES.get(category, CATEGORY_FEATURES["Smartphone"])
    key = "positive" if sentiment_type == "positive" else "negative"
    pool = features[key] if sentiment_type != "neutral" else features["positive"] + features["negative"]
    return random.sample(pool, min(2, len(pool)))


def generate_review(product, sentiment_type):
    cat = product["category"]
    f1, f2 = pick_features(cat, sentiment_type)
    competitor = COMPETITOR_BRANDS.get(product["brand"], "a competing brand")
    location = random.choice(LOCATIONS)
    duration = random.choice(DURATIONS)

    if sentiment_type == "positive":
        template = random.choice(POSITIVE_TEMPLATES)
    elif sentiment_type == "neutral":
        template = random.choice(NEUTRAL_TEMPLATES)
    else:
        template = random.choice(NEGATIVE_TEMPLATES)

    text = template.format(
        product=product["name"],
        brand=product["brand"],
        category=product["category"],
        feature1=f1,
        feature2=f2,
        competitor_brand=competitor,
        location=location,
        duration=duration,
    )
    return text


def sentiment_to_rating(sentiment_type):
    if sentiment_type == "positive":
        return random.choices([4, 5], weights=[30, 70])[0]
    elif sentiment_type == "neutral":
        return random.choices([3, 4], weights=[70, 30])[0]
    else:
        return random.choices([1, 2], weights=[60, 40])[0]


def generate_dataset(n=1000):
    end_date = datetime(2025, 12, 31)
    start_date = datetime(2024, 1, 1)
    date_range = (end_date - start_date).days

    sentiments = random.choices(
        ["positive", "neutral", "negative"],
        weights=[45, 25, 30],
        k=n,
    )

    records = []
    for i, sentiment_type in enumerate(sentiments):
        product = random.choice(PRODUCTS)
        review_text = generate_review(product, sentiment_type)
        date = start_date + timedelta(days=random.randint(0, date_range))
        rating = sentiment_to_rating(sentiment_type)
        helpful_votes = max(0, int(np.random.exponential(scale=3)))

        records.append({
            "review_id": f"R{i+1:05d}",
            "product_id": product["id"],
            "product_name": product["name"],
            "brand": product["brand"],
            "category": product["category"],
            "review_text": review_text,
            "rating": rating,
            "date": date.strftime("%Y-%m-%d"),
            "helpful_votes": helpful_votes,
        })

    return pd.DataFrame(records)


if __name__ == "__main__":
    out_path = Path(__file__).parent / "reviews.csv"
    print("Generating 1000 synthetic reviews...")
    df = generate_dataset(1000)
    df.to_csv(out_path, index=False)
    print(f"Saved {len(df)} reviews to {out_path}")
    print(df["category"].value_counts())
