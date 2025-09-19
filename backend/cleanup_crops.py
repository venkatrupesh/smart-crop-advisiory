from app import db, app, Crop

with app.app_context():
    deleted = Crop.query.filter(Crop.name.like('SampleCrop%')).delete(synchronize_session=False)
    db.session.commit()
    print(f"Deleted {deleted} placeholder crops.") 