import uuid


class ClusterData:
    def __init__(self, cluster_id: uuid.UUID = None, coords: tuple = (), images: list = None, esp: float = 0):
        if images is None:
            images = []
        if cluster_id is None:
            cluster_id = uuid.uuid4()
        self.clutser_id = cluster_id
        self.coord = coords
        self.images = []
        self.esp = esp
