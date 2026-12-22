import base64
import xml.etree.ElementTree as ET

from pilgrim_orchestrator.strategy.strategy import Strategy
from sqlalchemy import select

from travel_box_api.data.geocluster_model import GeoClusterModel
from travel_box_api.data.log import DEBUG_NO_KEY_COORD


# Get GPX file with geo informations of photos
class ExportClusterGPXStrategy(Strategy):
    def __init__(self):
        super().__init__()
        self.STRATEGY_CODE = "015"

    def __export_as_points(self):
        # Création de l'élément
        gpx = ET.Element("gpx")
        gpx.set("version", "1.1")
        gpx.set("creator", "Aigyre Consult")
        gpx.set("xsi:schemaLocation", "http://www.topografix.com/GPX/1/1 http://www.topografix.com/GPX/1/1/gpx.xsd")
        gpx.set("xmlns", "http://www.topografix.com/GPX/1/1")
        gpx.set("xmlns:xsi", "http://www.w3.org/2001/XMLSchema-instance")
        trk = ET.SubElement(gpx, "trk")
        trk_name = ET.SubElement(trk, "name")
        trk_name.text = "LazyGrouping"

        query = select(GeoClusterModel).where(GeoClusterModel.lat.is_not(None), GeoClusterModel.lon.is_not(None))
        geoclusters = GeoClusterModel.execute_query(query=query)

        for cluster in geoclusters:
            if cluster.lon == 0 and cluster.lat == 0:
                continue
            trk_cluster = None
            try:
                trk_cluster = ET.SubElement(trk, "wpt")
                trk_cluster.set("lon", str(cluster.lon))
                trk_cluster.set("lat", str(cluster.lat))
            except KeyError as e:
                self.log(
                    DEBUG_NO_KEY_COORD,
                    f"Can't find key {e} for cluster {cluster.cluster_id}",
                    cluster_id=cluster.cluster_id,
                )
                continue

            trk_name = ET.SubElement(trk_cluster, "name")
            if cluster.human_data_id:
                trk_name.text = cluster.human_data.get_location()
            elif cluster.external_data_id:
                trk_name.text = cluster.external_data.get_location()
            else:
                trk_name.text = str(cluster.cluster_id)

            trk_desc = ET.SubElement(trk_cluster, "desc")
            trk_desc.text = str(cluster.cluster_id)

        return ET.tostring(gpx)

    def process(self):
        gpx = self.__export_as_points()
        gpx_b64 = base64.b64encode(gpx).decode()
        return {"file": gpx_b64}
