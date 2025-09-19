from app import db, app, Crop

sample_crops = [
    # Vegetables
    {"name": "Tomato", "type": "Vegetable", "ideal_ph": "6.0-7.0", "ideal_soil": "Loamy", "ideal_temp": "18-27°C", "ideal_humidity": "50-70%", "ideal_rainfall": "600-800mm", "description": "Popular vegetable crop, rich in vitamins."},
    {"name": "Carrot", "type": "Vegetable", "ideal_ph": "6.0-6.8", "ideal_soil": "Sandy Loam", "ideal_temp": "16-22°C", "ideal_humidity": "60-70%", "ideal_rainfall": "700-900mm", "description": "Root vegetable, good for eyesight."},
    {"name": "Potato", "type": "Vegetable", "ideal_ph": "5.0-6.5", "ideal_soil": "Sandy Loam", "ideal_temp": "15-20°C", "ideal_humidity": "60-80%", "ideal_rainfall": "600-800mm", "description": "Staple food, rich in carbohydrates."},
    {"name": "Onion", "type": "Vegetable", "ideal_ph": "6.0-7.0", "ideal_soil": "Loamy", "ideal_temp": "13-24°C", "ideal_humidity": "60-70%", "ideal_rainfall": "650-750mm", "description": "Bulb vegetable, used in many cuisines."},
    {"name": "Cabbage", "type": "Vegetable", "ideal_ph": "6.0-7.5", "ideal_soil": "Loamy", "ideal_temp": "15-21°C", "ideal_humidity": "60-80%", "ideal_rainfall": "500-800mm", "description": "Leafy vegetable, rich in fiber."},
    {"name": "Brinjal", "type": "Vegetable", "ideal_ph": "5.5-6.5", "ideal_soil": "Sandy Loam", "ideal_temp": "21-30°C", "ideal_humidity": "60-70%", "ideal_rainfall": "600-800mm", "description": "Also known as eggplant, used in curries."},
    {"name": "Chili", "type": "Vegetable", "ideal_ph": "6.0-7.0", "ideal_soil": "Loamy", "ideal_temp": "20-30°C", "ideal_humidity": "60-70%", "ideal_rainfall": "600-1200mm", "description": "Spicy vegetable, used for flavoring."},
    {"name": "Pumpkin", "type": "Vegetable", "ideal_ph": "6.0-7.5", "ideal_soil": "Loamy", "ideal_temp": "18-27°C", "ideal_humidity": "60-80%", "ideal_rainfall": "500-700mm", "description": "Large fruit vegetable, used in pies and curries."},
    {"name": "Cucumber", "type": "Vegetable", "ideal_ph": "5.5-7.0", "ideal_soil": "Sandy Loam", "ideal_temp": "18-24°C", "ideal_humidity": "60-80%", "ideal_rainfall": "500-800mm", "description": "Cool, refreshing vegetable, eaten raw."},
    {"name": "Pea", "type": "Vegetable", "ideal_ph": "6.0-7.5", "ideal_soil": "Loamy", "ideal_temp": "13-18°C", "ideal_humidity": "60-80%", "ideal_rainfall": "600-1000mm", "description": "Legume, rich in protein."},
    {"name": "Okra", "type": "Vegetable", "ideal_ph": "6.0-6.8", "ideal_soil": "Sandy Loam", "ideal_temp": "24-30°C", "ideal_humidity": "60-70%", "ideal_rainfall": "700-1000mm", "description": "Also called lady's finger, mucilaginous pods."},
    {"name": "Cauliflower", "type": "Vegetable", "ideal_ph": "6.0-7.0", "ideal_soil": "Loamy", "ideal_temp": "15-20°C", "ideal_humidity": "60-80%", "ideal_rainfall": "600-800mm", "description": "White curd vegetable, rich in vitamin C."},
    {"name": "Radish", "type": "Vegetable", "ideal_ph": "6.0-7.0", "ideal_soil": "Sandy Loam", "ideal_temp": "10-18°C", "ideal_humidity": "60-80%", "ideal_rainfall": "500-700mm", "description": "Root vegetable, pungent flavor."},
    {"name": "Beetroot", "type": "Vegetable", "ideal_ph": "6.0-7.0", "ideal_soil": "Sandy Loam", "ideal_temp": "15-25°C", "ideal_humidity": "60-80%", "ideal_rainfall": "600-800mm", "description": "Root vegetable, deep red color."},
    {"name": "Bitter Gourd", "type": "Vegetable", "ideal_ph": "5.5-6.7", "ideal_soil": "Sandy Loam", "ideal_temp": "24-30°C", "ideal_humidity": "60-70%", "ideal_rainfall": "600-800mm", "description": "Bitter fruit vegetable, medicinal uses."},
    {"name": "Bottle Gourd", "type": "Vegetable", "ideal_ph": "6.0-7.5", "ideal_soil": "Sandy Loam", "ideal_temp": "24-30°C", "ideal_humidity": "60-70%", "ideal_rainfall": "600-800mm", "description": "Long, green vegetable, used in curries."},
    {"name": "Sweet Potato", "type": "Vegetable", "ideal_ph": "5.5-6.5", "ideal_soil": "Sandy Loam", "ideal_temp": "21-26°C", "ideal_humidity": "60-80%", "ideal_rainfall": "750-1000mm", "description": "Root vegetable, sweet taste."},
    {"name": "Turnip", "type": "Vegetable", "ideal_ph": "6.0-7.5", "ideal_soil": "Loamy", "ideal_temp": "10-18°C", "ideal_humidity": "60-80%", "ideal_rainfall": "500-700mm", "description": "Root vegetable, white and purple skin."},
    {"name": "Yam", "type": "Vegetable", "ideal_ph": "5.5-6.5", "ideal_soil": "Sandy Loam", "ideal_temp": "25-30°C", "ideal_humidity": "60-80%", "ideal_rainfall": "1000-1500mm", "description": "Tuber crop, starchy."},
    # Leafy Vegetables
    {"name": "Spinach", "type": "Leafy", "ideal_ph": "6.5-7.5", "ideal_soil": "Loamy", "ideal_temp": "10-24°C", "ideal_humidity": "60-80%", "ideal_rainfall": "400-600mm", "description": "Leafy green, high in iron and vitamins."},
    {"name": "Lettuce", "type": "Leafy", "ideal_ph": "6.0-7.0", "ideal_soil": "Loamy", "ideal_temp": "7-24°C", "ideal_humidity": "60-80%", "ideal_rainfall": "300-500mm", "description": "Common salad green, crisp leaves."},
    {"name": "Coriander", "type": "Leafy", "ideal_ph": "6.0-7.0", "ideal_soil": "Loamy", "ideal_temp": "17-27°C", "ideal_humidity": "60-80%", "ideal_rainfall": "500-700mm", "description": "Aromatic herb, used as garnish."},
    {"name": "Fenugreek", "type": "Leafy", "ideal_ph": "6.0-7.0", "ideal_soil": "Loamy", "ideal_temp": "10-25°C", "ideal_humidity": "60-80%", "ideal_rainfall": "400-600mm", "description": "Leafy green, slightly bitter taste."},
    {"name": "Amaranth", "type": "Leafy", "ideal_ph": "6.0-7.5", "ideal_soil": "Loamy", "ideal_temp": "20-30°C", "ideal_humidity": "60-80%", "ideal_rainfall": "400-600mm", "description": "Nutritious leafy green, red or green leaves."},
    {"name": "Mustard Greens", "type": "Leafy", "ideal_ph": "6.0-7.5", "ideal_soil": "Loamy", "ideal_temp": "10-25°C", "ideal_humidity": "60-80%", "ideal_rainfall": "400-600mm", "description": "Pungent leafy green, used in saag."},
    {"name": "Celery", "type": "Leafy", "ideal_ph": "6.0-7.0", "ideal_soil": "Loamy", "ideal_temp": "15-21°C", "ideal_humidity": "60-80%", "ideal_rainfall": "600-800mm", "description": "Crunchy stalk vegetable, used in salads."},
    {"name": "Parsley", "type": "Leafy", "ideal_ph": "6.0-7.0", "ideal_soil": "Loamy", "ideal_temp": "10-24°C", "ideal_humidity": "60-80%", "ideal_rainfall": "400-600mm", "description": "Herb, used as garnish and flavoring."},
    {"name": "Kale", "type": "Leafy", "ideal_ph": "6.0-7.5", "ideal_soil": "Loamy", "ideal_temp": "10-24°C", "ideal_humidity": "60-80%", "ideal_rainfall": "400-600mm", "description": "Leafy green, rich in vitamins."},
    {"name": "Swiss Chard", "type": "Leafy", "ideal_ph": "6.0-7.0", "ideal_soil": "Loamy", "ideal_temp": "10-24°C", "ideal_humidity": "60-80%", "ideal_rainfall": "400-600mm", "description": "Leafy green, colorful stems."},
    # Fruits
    {"name": "Mango", "type": "Fruit", "ideal_ph": "5.5-7.5", "ideal_soil": "Red/Black/Alluvial", "ideal_temp": "24-30°C", "ideal_humidity": "50-60%", "ideal_rainfall": "750-2500mm", "description": "Popular tropical fruit, sweet and juicy."},
    {"name": "Banana", "type": "Fruit", "ideal_ph": "6.5-7.5", "ideal_soil": "Rich Loamy/Alluvial", "ideal_temp": "20-35°C", "ideal_humidity": "75-85%", "ideal_rainfall": "1000-2500mm", "description": "Tropical fruit, high in potassium."},
    {"name": "Apple", "type": "Fruit", "ideal_ph": "5.5-6.5", "ideal_soil": "Loamy", "ideal_temp": "18-24°C", "ideal_humidity": "50-80%", "ideal_rainfall": "1000-1500mm", "description": "Temperate fruit, crisp and sweet."},
    {"name": "Orange", "type": "Fruit", "ideal_ph": "5.5-6.5", "ideal_soil": "Loamy", "ideal_temp": "13-37°C", "ideal_humidity": "50-70%", "ideal_rainfall": "750-2500mm", "description": "Citrus fruit, rich in vitamin C."},
    {"name": "Papaya", "type": "Fruit", "ideal_ph": "6.0-6.5", "ideal_soil": "Loamy", "ideal_temp": "21-33°C", "ideal_humidity": "60-85%", "ideal_rainfall": "1000-2000mm", "description": "Tropical fruit, digestive benefits."},
    {"name": "Pomegranate", "type": "Fruit", "ideal_ph": "5.5-7.0", "ideal_soil": "Loamy", "ideal_temp": "25-35°C", "ideal_humidity": "50-60%", "ideal_rainfall": "500-800mm", "description": "Fruit with juicy red seeds."},
    {"name": "Grape", "type": "Fruit", "ideal_ph": "6.5-7.5", "ideal_soil": "Loamy", "ideal_temp": "15-40°C", "ideal_humidity": "50-60%", "ideal_rainfall": "600-800mm", "description": "Fruit for eating and winemaking."},
    {"name": "Guava", "type": "Fruit", "ideal_ph": "5.0-7.0", "ideal_soil": "Loamy", "ideal_temp": "23-28°C", "ideal_humidity": "60-80%", "ideal_rainfall": "1000-2000mm", "description": "Tropical fruit, high in vitamin C."},
    {"name": "Pineapple", "type": "Fruit", "ideal_ph": "4.5-6.5", "ideal_soil": "Sandy Loam", "ideal_temp": "18-32°C", "ideal_humidity": "70-80%", "ideal_rainfall": "1000-1500mm", "description": "Tropical fruit, sweet and tangy."},
    {"name": "Watermelon", "type": "Fruit", "ideal_ph": "6.0-7.5", "ideal_soil": "Sandy Loam", "ideal_temp": "22-35°C", "ideal_humidity": "60-80%", "ideal_rainfall": "400-600mm", "description": "Large, juicy fruit, summer favorite."},
    {"name": "Pear", "type": "Fruit", "ideal_ph": "6.0-7.5", "ideal_soil": "Loamy", "ideal_temp": "13-24°C", "ideal_humidity": "50-70%", "ideal_rainfall": "600-800mm", "description": "Sweet, juicy fruit, temperate regions."},
    {"name": "Peach", "type": "Fruit", "ideal_ph": "6.0-7.0", "ideal_soil": "Loamy", "ideal_temp": "20-30°C", "ideal_humidity": "50-70%", "ideal_rainfall": "600-800mm", "description": "Soft, juicy fruit, temperate regions."},
    {"name": "Plum", "type": "Fruit", "ideal_ph": "5.5-6.5", "ideal_soil": "Loamy", "ideal_temp": "15-30°C", "ideal_humidity": "50-70%", "ideal_rainfall": "600-800mm", "description": "Stone fruit, sweet and tart."},
    {"name": "Cherry", "type": "Fruit", "ideal_ph": "6.0-7.5", "ideal_soil": "Loamy", "ideal_temp": "15-25°C", "ideal_humidity": "50-70%", "ideal_rainfall": "600-800mm", "description": "Small, red fruit, sweet or sour."},
    {"name": "Strawberry", "type": "Fruit", "ideal_ph": "5.5-6.5", "ideal_soil": "Sandy Loam", "ideal_temp": "15-25°C", "ideal_humidity": "60-80%", "ideal_rainfall": "600-800mm", "description": "Red, juicy fruit, eaten fresh."},
    {"name": "Lime", "type": "Fruit", "ideal_ph": "6.0-7.5", "ideal_soil": "Loamy", "ideal_temp": "20-30°C", "ideal_humidity": "60-80%", "ideal_rainfall": "750-1500mm", "description": "Citrus fruit, sour taste."},
    {"name": "Lemon", "type": "Fruit", "ideal_ph": "5.5-7.0", "ideal_soil": "Loamy", "ideal_temp": "20-30°C", "ideal_humidity": "60-80%", "ideal_rainfall": "750-1500mm", "description": "Citrus fruit, used for juice."},
    {"name": "Fig", "type": "Fruit", "ideal_ph": "6.0-6.5", "ideal_soil": "Loamy", "ideal_temp": "15-30°C", "ideal_humidity": "50-70%", "ideal_rainfall": "600-800mm", "description": "Sweet fruit, eaten fresh or dried."},
    {"name": "Jackfruit", "type": "Fruit", "ideal_ph": "6.0-7.5", "ideal_soil": "Loamy", "ideal_temp": "24-32°C", "ideal_humidity": "60-80%", "ideal_rainfall": "1500-2000mm", "description": "Large tropical fruit, edible bulbs."},
    # Flowers
    {"name": "Rose", "type": "Flower", "ideal_ph": "6.0-7.0", "ideal_soil": "Loamy", "ideal_temp": "15-28°C", "ideal_humidity": "60-70%", "ideal_rainfall": "600-1200mm", "description": "Ornamental flower, fragrant blooms."},
    {"name": "Marigold", "type": "Flower", "ideal_ph": "6.0-7.5", "ideal_soil": "Well-drained Loamy", "ideal_temp": "18-30°C", "ideal_humidity": "60-70%", "ideal_rainfall": "500-800mm", "description": "Bright yellow/orange flowers, pest repellent."},
    {"name": "Jasmine", "type": "Flower", "ideal_ph": "6.0-7.5", "ideal_soil": "Well-drained Sandy Loam", "ideal_temp": "15-30°C", "ideal_humidity": "60-80%", "ideal_rainfall": "600-1200mm", "description": "Fragrant white flowers, used in perfumes."},
    {"name": "Sunflower", "type": "Flower", "ideal_ph": "6.0-7.5", "ideal_soil": "Loamy", "ideal_temp": "20-25°C", "ideal_humidity": "60-70%", "ideal_rainfall": "500-800mm", "description": "Large yellow flowers, oilseed crop."},
    {"name": "Daisy", "type": "Flower", "ideal_ph": "6.0-7.0", "ideal_soil": "Loamy", "ideal_temp": "15-25°C", "ideal_humidity": "60-70%", "ideal_rainfall": "500-800mm", "description": "White-petaled flower, ornamental."},
    {"name": "Tulip", "type": "Flower", "ideal_ph": "6.0-7.0", "ideal_soil": "Sandy Loam", "ideal_temp": "10-18°C", "ideal_humidity": "60-70%", "ideal_rainfall": "400-600mm", "description": "Spring-blooming bulb flower."},
    {"name": "Lily", "type": "Flower", "ideal_ph": "6.0-7.0", "ideal_soil": "Loamy", "ideal_temp": "15-25°C", "ideal_humidity": "60-70%", "ideal_rainfall": "500-800mm", "description": "Large, fragrant flowers, many colors."},
    {"name": "Orchid", "type": "Flower", "ideal_ph": "5.5-6.5", "ideal_soil": "Well-drained", "ideal_temp": "15-30°C", "ideal_humidity": "60-80%", "ideal_rainfall": "600-1200mm", "description": "Exotic flowers, many varieties."},
    {"name": "Chrysanthemum", "type": "Flower", "ideal_ph": "6.0-7.0", "ideal_soil": "Loamy", "ideal_temp": "15-25°C", "ideal_humidity": "60-70%", "ideal_rainfall": "500-800mm", "description": "Autumn-blooming, many colors."},
    {"name": "Zinnia", "type": "Flower", "ideal_ph": "5.5-7.5", "ideal_soil": "Loamy", "ideal_temp": "15-25°C", "ideal_humidity": "60-70%", "ideal_rainfall": "400-600mm", "description": "Bright, daisy-like flowers."},
]

with app.app_context():
    for crop in sample_crops:
        if not Crop.query.filter_by(name=crop["name"]).first():
            db.session.add(Crop(**crop))
    db.session.commit()
    print("Sample crops added!") 