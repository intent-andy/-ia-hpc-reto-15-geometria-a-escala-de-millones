from dataclasses import dataclass
import numpy as np


@dataclass
class DetectorPlane:
    lx: float   # mm
    ly: float
    x: float
    z: float
    thickness: float

    def contains(self, x, y):
        return (
            abs(x - self.x) <= self.lx / 2
            and abs(y) <= self.ly / 2
        )

    @property
    def z_min(self):
        return self.z - self.thickness / 2

    @property
    def z_max(self):
        return self.z + self.thickness / 2


@dataclass
class MuNRA:
    top: DetectorPlane
    bottom: DetectorPlane

    def intersects(self, x0, y0, theta, phi):

        dx = np.sin(theta) * np.cos(phi)
        dy = np.sin(theta) * np.sin(phi)
        dz = -np.cos(theta)

        if dz == 0:
            return None

        def crosses_detector(det):

            t_in = det.z_max / dz
            x_in = x0 + t_in * dx
            y_in = y0 + t_in * dy

            t_out = det.z_min / dz
            x_out = x0 + t_out * dx
            y_out = y0 + t_out * dy

            hit = (
                det.contains(x_in, y_in)
                and det.contains(x_out, y_out)
            )

            return {
                "hit": hit,
                "x_in": x_in,
                "y_in": y_in,
                "x_out": x_out,
                "y_out": y_out,
            }

        top_hit = crosses_detector(
            self.top
        )

        bottom_hit = crosses_detector(
            self.bottom
        )

        hit_top = top_hit["hit"]
        hit_bottom = bottom_hit["hit"]

        if not hit_top and not hit_bottom:
            return None

        if hit_top and hit_bottom:
            event_type = "coinc"

        elif hit_top:
            event_type = "top_only"

        else:
            event_type = "bottom_only"

        x_top = (top_hit["x_in"] + top_hit["x_out"]) / 2

        y_top = (top_hit["y_in"] + top_hit["y_out"]) / 2

        x_bottom = (bottom_hit["x_in"] + bottom_hit["x_out"]) / 2

        y_bottom = (bottom_hit["y_in"] + bottom_hit["y_out"]) / 2

        projected_distance = np.sqrt((x_bottom - x_top)**2 + (y_bottom - y_top)**2)

        track_length = np.sqrt((x_bottom - x_top)**2 + (y_bottom - y_top)**2 + (self.bottom.z - self.top.z)**2)

        slope_x = ((x_bottom - x_top)/ (self.bottom.z - self.top.z))

        slope_y = ((y_bottom - y_top)/ (self.bottom.z - self.top.z))

        return {
            "event_type": event_type,

            "x_top": x_top,"y_top": y_top,

            "x_bottom": x_bottom,"y_bottom": y_bottom,

            "track_length": track_length,"projected_distance": projected_distance,

            "slope_x": slope_x, "slope_y": slope_y,
	}
