
# xml2altimetria.py
# -*- coding: utf-8 -*-

"""
Genera un perfil de altimetría en formato SVG
a partir del archivo etapaEsquema.xml.
"""

import xml.etree.ElementTree as ET


class Svg(object):
    """Genera archivos SVG con líneas, polilíneas y textos."""

    def __init__(self, ancho, alto):
        self.ancho = ancho
        self.alto = alto
        self.raiz = ET.Element(
            'svg',
            xmlns="http://www.w3.org/2000/svg",
            version="1.1",
            width=str(ancho),
            height=str(alto),
            viewBox="0 0 {} {}".format(ancho, alto)
        )

    def addLine(self, x1, y1, x2, y2, color, ancho):
        """Añade una línea."""
        ET.SubElement(
            self.raiz, 'line',
            x1=str(x1), y1=str(y1),
            x2=str(x2), y2=str(y2),
            stroke=color,
            **{'stroke-width': str(ancho)}
        )

    def addPolyline(self, puntos, color, ancho, relleno):
        """Añade una polilínea."""
        ET.SubElement(
            self.raiz, 'polyline',
            points=puntos,
            stroke=color,
            **{
                'stroke-width': str(ancho),
                'fill': relleno,
                'stroke-linejoin': 'round',
                'stroke-linecap': 'round'
            }
        )

    def addText(self, texto, x, y, tamano, color,
                ancla="middle", negrita=False):
        """Añade un texto."""
        atributos = {
            'x': str(x),
            'y': str(y),
            'font-family': 'Arial',
            'font-size': str(tamano),
            'fill': color,
            'text-anchor': ancla
        }

        if negrita:
            atributos['font-weight'] = 'bold'

        elemento = ET.SubElement(self.raiz, 'text', atributos)
        elemento.text = str(texto)
        
    def addTextVertical(self, texto, x, y, tamano, color):
        """Añade un texto escrito en vertical."""
        atributos = {
            'x': str(x),
            'y': str(y),
            'font-family': 'Arial',
            'font-size': str(tamano),
            'fill': color,
            'text-anchor': 'start',
            'transform': 'rotate(-90 {}, {})'.format(x, y)
        }

        elemento = ET.SubElement(self.raiz, 'text', atributos)
        elemento.text = str(texto)

    def escribir(self, nombreArchivo):
        """Escribe el archivo SVG."""
        arbol = ET.ElementTree(self.raiz)
        ET.indent(arbol)
        arbol.write(
            nombreArchivo,
            encoding='utf-8',
            xml_declaration=True
        )


class Xml2Altimetria(object):
    """Lee el XML y genera la altimetría de la etapa."""

    def __init__(self):
        self.nombreXML = "etapaEsquema.xml"
        self.nombreSVG = "altimetria.svg"
        self.namespaces = {'uniovi': 'http://www.uniovi.es'}

        try:
            self.arbol = ET.parse(self.nombreXML)
        except IOError:
            print("No se encuentra el archivo", self.nombreXML)
            exit()
        except ET.ParseError:
            print("Error procesando el archivo", self.nombreXML)
            exit()

        self.raiz = self.arbol.getroot()
        self.svg = Svg(1200, 650)

        self.margenIzquierdo = 85
        self.margenDerecho = 35
        self.margenSuperior = 75
        self.margenInferior = 85

        self.anchoGrafico = (
            self.svg.ancho - self.margenIzquierdo
            - self.margenDerecho
        )
        self.altoGrafico = (
            self.svg.alto - self.margenSuperior
            - self.margenInferior
        )

    def obtenerCoordenadasAltimetria(self):
        """Obtiene por XPath las distancias y altitudes."""

        datos = []

        # Salida: distancia 0 km
        salida = self.raiz.find(
            './/uniovi:salida', self.namespaces
        )
        altitud = float(
            salida.find('uniovi:altitud', self.namespaces).text
        )
        datos.append((0.0, altitud))

        # Puntos de la etapa
        puntos = self.raiz.findall(
            './/uniovi:punto', self.namespaces
        )

        for punto in puntos:
            distancia = float(
                punto.find(
                    'uniovi:distancia', self.namespaces
                ).text
            )
            altitud = float(
                punto.find(
                    'uniovi:altitud', self.namespaces
                ).text
            )
            datos.append((distancia, altitud))

        # Hitos: puertos y sprint
        hitos = self.raiz.findall(
            './/uniovi:hito', self.namespaces
        )

        for hito in hitos:
            distancia = float(
                hito.find(
                    'uniovi:distancia', self.namespaces
                ).text
            )
            altitud = float(
                hito.find(
                    'uniovi:altitud', self.namespaces
                ).text
            )
            datos.append((distancia, altitud))

        # Meta
        meta = self.raiz.find(
            './/uniovi:meta', self.namespaces
        )
        distancia = float(
            self.raiz.find(
                './/uniovi:kilometros', self.namespaces
            ).text
        )
        altitud = float(
            meta.find('uniovi:altitud', self.namespaces).text
        )
        datos.append((distancia, altitud))

        # Ordenar todos los datos por distancia
        datos.sort(key=lambda dato: dato[0])

        return datos

    def convertirX(self, distancia, distanciaMaxima):
        """Transforma kilómetros en coordenadas horizontales."""
        return (
            self.margenIzquierdo
            + distancia / distanciaMaxima * self.anchoGrafico
        )

    def convertirY(self, altitud, altitudMaxima):
        """Transforma metros en coordenadas verticales."""
        return (
            self.margenSuperior
            + (altitudMaxima - altitud)
            / altitudMaxima * self.altoGrafico
        )

    def dibujarEjes(self, distanciaMaxima, altitudMaxima):
        """Dibuja los ejes y las líneas de la escala."""

        xInicio = self.margenIzquierdo
        xFin = self.margenIzquierdo + self.anchoGrafico
        yInicio = self.margenSuperior
        yFin = self.margenSuperior + self.altoGrafico

        # Líneas horizontales y etiquetas de altitud
        for metros in range(0, int(altitudMaxima) + 1, 500):
            y = self.convertirY(metros, altitudMaxima)

            self.svg.addLine(
                xInicio, y, xFin, y, '#dddddd', 1
            )
            self.svg.addText(
                metros, xInicio - 12, y + 5,
                13, '#444444', 'end'
            )

        # Líneas verticales y etiquetas de distancia
        for km in range(0, int(distanciaMaxima) + 1, 20):
            x = self.convertirX(km, distanciaMaxima)

            self.svg.addLine(
                x, yInicio, x, yFin, '#eeeeee', 1
            )
            self.svg.addText(
                km, x, yFin + 25, 13, '#444444'
            )

        # Ejes principales
        self.svg.addLine(
            xInicio, yInicio, xInicio, yFin, '#222222', 2
        )
        self.svg.addLine(
            xInicio, yFin, xFin, yFin, '#222222', 2
        )

        self.svg.addText(
            "Distancia (km)",
            xInicio + self.anchoGrafico / 2,
            yFin + 60, 16, '#222222'
        )

        self.svg.addText(
            "Altitud (m)",
            25, yInicio + self.altoGrafico / 2,
            15, '#222222'
        )

    def dibujarPerfil(self, datos, distanciaMaxima, altitudMaxima):
        """Dibuja el perfil de la etapa mediante una polilínea."""

        coordenadas = []

        for distancia, altitud in datos:
            x = self.convertirX(distancia, distanciaMaxima)
            y = self.convertirY(altitud, altitudMaxima)
            coordenadas.append(
                "{:.2f},{:.2f}".format(x, y)
            )

        # Cerrar la polilínea por la parte inferior para rellenarla
        xMeta = self.convertirX(distanciaMaxima, distanciaMaxima)
        ySuelo = self.convertirY(0, altitudMaxima)
        xSalida = self.convertirX(0, distanciaMaxima)

        perfilRelleno = (
            coordenadas
            + [
                "{:.2f},{:.2f}".format(xMeta, ySuelo),
                "{:.2f},{:.2f}".format(xSalida, ySuelo)
            ]
        )

        self.svg.addPolyline(
            " ".join(perfilRelleno),
            '#cc3333', 2, '#f4cccc'
        )

        # Dibujar encima la línea del perfil
        self.svg.addPolyline(
            " ".join(coordenadas),
            '#cc2222', 3, 'none'
        )
        
    def dibujarNombresPuntos(self, distanciaMaxima, altitudMaxima):
        # Altura de las etiquetas de los puntos normales
        alturaNombrePuntos = self.margenSuperior + 20

        # Altura diferente para las etiquetas de los hitos
        alturaNombreHitos = self.margenSuperior + 150

        # Dibujar los nombres de los puntos anónimos que tengan nombre
        puntos = self.raiz.findall(
            './/uniovi:puntosAnonimos/uniovi:punto',
            self.namespaces
        )

        for punto in puntos:
            nombre = punto.find('uniovi:nombre', self.namespaces)
            distancia = punto.find('uniovi:distancia', self.namespaces)
            altitud = punto.find('uniovi:altitud', self.namespaces)

            # Algunos puntos no tienen nombre
            if nombre is None or distancia is None or altitud is None:
                continue

            x = self.convertirX(float(distancia.text), distanciaMaxima)
            yPunto = self.convertirY(float(altitud.text), altitudMaxima)

            # Línea que conecta el nombre con el punto del perfil
            self.svg.addLine(
                x, alturaNombrePuntos + 5,
                x, yPunto, '#222222', 1
            )

            # Nombre del punto en vertical
            self.svg.addTextVertical(
                nombre.text, x - 3,
                alturaNombrePuntos, 11, '#222222'
            )

        # Dibujar los nombres de los hitos en otra altura
        hitos = self.raiz.findall(
            './/uniovi:hitos/uniovi:hito',
            self.namespaces
        )

        for hito in hitos:
            tipo = hito.find('uniovi:tipo', self.namespaces)
            distancia = hito.find('uniovi:distancia', self.namespaces)
            altitud = hito.find('uniovi:altitud', self.namespaces)

            if tipo is None or distancia is None or altitud is None:
                continue

            x = self.convertirX(float(distancia.text), distanciaMaxima)
            yPunto = self.convertirY(float(altitud.text), altitudMaxima)

           

            # Tipo de hito en vertical
        self.svg.addTextVertical(
                tipo.text, x - 3,
                alturaNombreHitos, 11, '#222222'
            )

        # Dibujar el nombre de la salida obtenido del XML
        salida = self.raiz.find('.//uniovi:salida', self.namespaces)

        if salida is not None:
            nombreSalida = salida.find('uniovi:lugar', self.namespaces)
            altitudSalida = salida.find('uniovi:altitud', self.namespaces)

            if nombreSalida is not None and altitudSalida is not None:
                x = self.convertirX(0, distanciaMaxima)
                yPunto = self.convertirY(
                    float(altitudSalida.text), altitudMaxima
                    )

                self.svg.addLine(
                    x, alturaNombrePuntos + 5,
                    x, yPunto, '#222222', 1
                )

                self.svg.addTextVertical(
                    nombreSalida.text.split(' - ')[0], x - 3,
                    alturaNombrePuntos, 11, '#222222'
                )

        # Dibujar el nombre de la meta obtenido del XML
        meta = self.raiz.find('.//uniovi:meta', self.namespaces)

        if meta is not None:
            nombreMeta = meta.find('uniovi:lugar', self.namespaces)
            altitudMeta = meta.find('uniovi:altitud', self.namespaces)

            if nombreMeta is not None and altitudMeta is not None:
                x = self.convertirX(distanciaMaxima, distanciaMaxima)
                yPunto = self.convertirY(
                    float(altitudMeta.text), altitudMaxima
                )

                self.svg.addLine(
                    x, alturaNombrePuntos + 5,
                    x, yPunto, '#222222', 1
                )

                self.svg.addTextVertical(
                    nombreMeta.text, x - 3,
                    alturaNombrePuntos, 11, '#222222'
                )

    def generarSVG(self):
        """Genera el perfil completo de altimetría."""

        datos = self.obtenerCoordenadasAltimetria()

        distanciaMaxima = max(dato[0] for dato in datos)
        altitudRealMaxima = max(dato[1] for dato in datos)

        # Redondear la escala vertical al siguiente múltiplo de 500
        altitudMaxima = (
            int(altitudRealMaxima / 500) + 1
        ) * 500

        self.svg.addText(
            "Perfil de altimetría - La Vuelta 2026",
            self.svg.ancho / 2, 35, 23, '#222222',
            negrita=True
        )

        self.dibujarPerfil(datos, distanciaMaxima, altitudMaxima)
        self.dibujarEjes(distanciaMaxima, altitudMaxima)
        self.dibujarNombresPuntos(
            distanciaMaxima, altitudMaxima
        )

        self.svg.escribir(self.nombreSVG)
        print("Creado el archivo:", self.nombreSVG)

    def main(self):
        """Método principal."""
        self.generarSVG()


if __name__ == "__main__":
    programa = Xml2Altimetria()
    programa.main()
