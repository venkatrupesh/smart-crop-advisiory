from app import db, app, Soil

sample_soils = [
    {
        "name": "Alluvial",
        "ph": 6.5,
        "nutrients": "N, P, K (moderate)",
        "texture": "Sandy loam",
        "region": "Indo-Gangetic plains",
        "description": "Fertile, good for rice, wheat, sugarcane, cotton."
    },
    {
        "name": "Black",
        "ph": 7.5,
        "nutrients": "High in Ca, Mg, Fe",
        "texture": "Clayey",
        "region": "Deccan plateau",
        "description": "Retains moisture, ideal for cotton, soybean, pulses."
    },
    {
        "name": "Red",
        "ph": 6.0,
        "nutrients": "Low N, P; rich Fe",
        "texture": "Sandy to loamy",
        "region": "Tamil Nadu, Karnataka",
        "description": "Well-drained, needs fertilizers, good for groundnut, millets, potato."
    },
    {
        "name": "Laterite",
        "ph": 5.5,
        "nutrients": "Low N, P, K",
        "texture": "Clayey",
        "region": "Western/Eastern Ghats",
        "description": "Acidic, needs lime/fertilizer, good for tea, coffee, cashew, coconut."
    },
    {
        "name": "Desert",
        "ph": 8.0,
        "nutrients": "Poor organic, low N, P",
        "texture": "Sandy",
        "region": "Rajasthan, Gujarat",
        "description": "Poor fertility, needs irrigation, good for barley, millet, dates."
    },
    {
        "name": "Mountain",
        "ph": 5.0,
        "nutrients": "Low N, P, K",
        "texture": "Loamy",
        "region": "Himalayas",
        "description": "Acidic, rich in humus, good for tea, fruits, potatoes."
    },
    {
        "name": "Peaty",
        "ph": 4.5,
        "nutrients": "High organic, low P, K",
        "texture": "Silty/Clayey",
        "region": "Kerala, Orissa",
        "description": "Acidic, waterlogged, good for rice, jute."
    },
    {
        "name": "Saline",
        "ph": 8.5,
        "nutrients": "High soluble salts",
        "texture": "Variable",
        "region": "Gujarat, UP, Punjab",
        "description": "Poor fertility, needs reclamation, suitable for salt-tolerant crops."
    },
    {
        "name": "Brown",
        "ph": 7.0,
        "nutrients": "Moderate N, P, K",
        "texture": "Loamy",
        "region": "Kashmir, HP",
        "description": "Good for orchards, wheat, maize."
    }
]

with app.app_context():
    for soil in sample_soils:
        if not Soil.query.filter_by(name=soil["name"]).first():
            db.session.add(Soil(**soil))
    db.session.commit()
    print("Sample soils added!") 