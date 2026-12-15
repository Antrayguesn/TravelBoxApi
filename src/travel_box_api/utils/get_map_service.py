from travel_box_api.data.geocluster_model import GeoClusterModel


def get_map():
    path_map = {}

    geo_clusters = GeoClusterModel.get_all()

    for geo_cluster in geo_clusters:
        geodata = geo_cluster.human_data

        if not geodata:
            if not geo_cluster.external_data:
                continue
            geodata = geo_cluster.external_data

        levels = [
            geodata.continent,
            geodata.country,
        ]

        if geodata.city:
            levels.append(geodata.city)

        if geodata.place:
            levels.append(geodata.place)

        current_level = path_map

        for index, level in enumerate(levels):
            if not level:
                continue

            if level not in current_level:
                current_level[level] = {
                    "children": {},
                    "is_leaf": False,
                    "cluster_id": None
                }

            if index == len(levels) - 1:
                current_level[level]["is_leaf"] = True
                current_level[level]["cluster_id"] = geo_cluster.cluster_id

            current_level = current_level[level]["children"]

    return path_map
