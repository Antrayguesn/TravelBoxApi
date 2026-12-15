import uuid


class ClusterData:
    def __init__(self, cluster_id: uuid.uuid4 = None, coords: tuple = (), images: list = [], esp: float = None):
        self.clutser_id = cluster_id
        self.coord = coords
        self.images = []
        self.esp = esp
