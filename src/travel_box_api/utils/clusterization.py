import copy
import uuid

import numpy as np
from pilgrim_orchestrator.service.log import get_logger, log_event
from sklearn.cluster import DBSCAN

from travel_box_api.data.cluster_data import ClusterData
from travel_box_api.data.image_data import ImageData
from travel_box_api.data.log import WARNING_NO_IMAGES_TO_CLUSTER

logger = get_logger(__package__.split(".")[0])


def _create_clusterize(images: list[ImageData], eps_km: float) -> dict[uuid.UUID, ClusterData]:
    images_with_coords = [image for image in images if image.coord]

    if not images_with_coords:
        log_event(logger, WARNING_NO_IMAGES_TO_CLUSTER, "No images founded")
        return {}

    coords = np.asarray([image.coord for image in images_with_coords], dtype=np.float64)

    # Conversion en radians
    eps_in_radians = eps_km / 6371

    # Clustering by DBSCAN
    db = DBSCAN(eps=eps_in_radians, min_samples=3, metric="haversine").fit(np.radians(coords))

    # labelize photo paths
    clusters = {}
    label_to_uuid = {}
    centroid_sums = {}
    centroid_counts = {}

    for label, image, _ in zip(db.labels_, images_with_coords, coords, strict=True):
        if label == -1:
            continue

        if label not in label_to_uuid:
            label_to_uuid[label] = uuid.uuid4()

        cluster_id = label_to_uuid[label]

        clusters.setdefault(cluster_id, ClusterData(cluster_id=cluster_id, esp=eps_km))
        clusters[cluster_id].images.append(image.image_id)

        if cluster_id not in centroid_sums:
            centroid_counts[cluster_id] = 0
            centroid_sums[cluster_id] = np.zeros(2)

        centroid_counts[cluster_id] += 1
        centroid_sums[cluster_id] += np.array(image.coord)

    for cluster_id, cluster in clusters.items():
        np_coord = tuple(centroid_sums[cluster_id] / centroid_counts[cluster_id])
        cluster.coord = (float(np_coord[0]), float(np_coord[1]))
        cluster.esp = eps_km

    return clusters


def compute_centroid(data_images: dict):
    for cluster_id, cluster in copy.deepcopy(data_images).items():
        if (
            "photos" in cluster
            and "coord" in cluster["photos"]
            and ("centroid" not in cluster or cluster["centroid"] is None)
            and ("imported" not in cluster or not cluster["imported"])
        ):
            cluster_coords = np.array([data["coord"] for _, data in cluster["photos"].items()])
            centroid = cluster_coords.mean(axis=0)
            data_images[cluster_id]["centroid"] = tuple(centroid)
    return data_images


def clusterize(images: list[ImageData], eps_km: float):
    return _create_clusterize(images, eps_km)
