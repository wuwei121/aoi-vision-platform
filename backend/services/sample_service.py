from models.sample_image import SampleImage


class SampleService:
    @staticmethod
    def list_samples():
        return SampleImage.query.order_by(SampleImage.id.asc()).all()
