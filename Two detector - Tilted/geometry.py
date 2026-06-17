"""
Módulo de geometría paramétrica.
Define clases de datos (dataclasses) para instanciar en 3D
los planos del detector y proveer funciones analíticas de intersección.
"""
from dataclasses import dataclass
import numpy as np


@dataclass
class DetectorPlane:
    """Modela una única placa física del detector."""
    lx: float   # mm
    ly: float
    x: float
    z: float
    thickness: float

    def contains(self, x, y):
        """Verifica el cruce de fronteras en el plano de la cara superior/inferior."""
        return (
            abs(x - self.x) <= self.lx / 2
            and abs(y) <= self.ly / 2
        )

    @property
    def z_min(self):
        """Coordenada Z para el borde inferior del volumen (considerando grosor)."""
        return self.z - self.thickness / 2

    @property
    def z_max(self):
        """Coordenada Z para el borde superior del volumen (considerando grosor)."""
        return self.z + self.thickness / 2


@dataclass
class MuNRA:
    """Clase envolvente que gestiona ambas placas como un único sistema."""
    top: DetectorPlane
    bottom: DetectorPlane

    def intersects(self, x0, y0, theta, phi):
        """
        Calcula la ruta 3D y su intersección a través del grosor de ambos detectores.
        Retorna clasificaciones descriptivas y puntos de penetración.
        """

        # Cálculo de los cosenos directores espaciales de la partícula
        dx = np.sin(theta) * np.cos(phi)
        dy = np.sin(theta) * np.sin(phi)
        dz = -np.cos(theta)

        # Evita un error aritmético si la trayectoria es perpendicular al vector Z
        if dz == 0:
            return None

        def crosses_detector(det):
            """Función anidada para resolver la intersección lineal contra un único bloque."""
            # Parámetro t de intersección para la cara superior de la placa
            t_in = det.z_max / dz
            x_in = x0 + t_in * dx
            y_in = y0 + t_in * dy

            # Parámetro t de intersección para la cara inferior de la placa
            t_out = det.z_min / dz
            x_out = x0 + t_out * dx
            y_out = y0 + t_out * dy

            # Un 'hit' verdadero debe penetrar limpiamente el volumen superior y salir por el inferior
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

        # Ejecuta la comprobación por placa
        top_hit = crosses_detector(
            self.top
        )

        bottom_hit = crosses_detector(
            self.bottom
        )

        # Extracción booleana de aciertos
        hit_top = top_hit["hit"]
        hit_bottom = bottom_hit["hit"]

        # Si el muón no cruza absolutamente nada, se descarta el procesamiento
        if not hit_top and not hit_bottom:
            return None

        # Asignación de estado o categoría (coincidencia, sólo top, sólo bottom)
        if hit_top and hit_bottom:
            event_type = "coinc"

        elif hit_top:
            event_type = "top_only"

        else:
            event_type = "bottom_only"

        # Coordenadas medias aritméticas usadas para simplificar el cálculo de distancias
        x_top = (top_hit["x_in"] + top_hit["x_out"]) / 2

        y_top = (top_hit["y_in"] + top_hit["y_out"]) / 2

        x_bottom = (bottom_hit["x_in"] + bottom_hit["x_out"]) / 2

        y_bottom = (bottom_hit["y_in"] + bottom_hit["y_out"]) / 2

        # Distancia entre puntos geométricos proyectada ortogonalmente
        projected_distance = np.sqrt((x_bottom - x_top)**2 + (y_bottom - y_top)**2)

        # Largo de ruta real usando cálculo hipotenusal 3D completo
        track_length = np.sqrt((x_bottom - x_top)**2 + (y_bottom - y_top)**2 + (self.bottom.z - self.top.z)**2)

        # Pendientes de trazado 
        slope_x = ((x_bottom - x_top)/ (self.bottom.z - self.top.z))

        slope_y = ((y_bottom - y_top)/ (self.bottom.z - self.top.z))

        return {
            "event_type": event_type,

            "x_top": x_top,"y_top": y_top,

            "x_bottom": x_bottom,"y_bottom": y_bottom,

            "track_length": track_length,"projected_distance": projected_distance,

            "slope_x": slope_x, "slope_y": slope_y,
	}