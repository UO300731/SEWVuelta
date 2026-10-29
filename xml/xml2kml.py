# xml2kml.py
# -*- coding: utf-8 -*-

"""
Genera un archivo KML a partir de un archivo XML
con la información de una etapa de La Vuelta.

@author: Universidad de Oviedo
"""

import xml.etree.ElementTree as ET


class Kml(object):

    """
    Genera archivo KML con puntos y líneas
    """

    def __init__(self):
        """
        Crea el elemento raíz y el espacio de nombres
        """
        self.raiz = ET.Element(
            'kml',
            xmlns="http://www.opengis.net/kml/2.2"
        )
        self.doc = ET.SubElement(self.raiz, 'Document')

    def addPlacemark(self, nombre, descripcion, long, lat, alt,
                     modoAltitud, color):
        """
        Añade un elemento <Placemark> con un punto <Point>
        """
        pm = ET.SubElement(self.doc, 'Placemark')
        ET.SubElement(pm, 'name').text = nombre
        ET.SubElement(pm, 'description').text = descripcion

        punto = ET.SubElement(pm, 'Point')
        ET.SubElement(punto, 'coordinates').text = \
            '{},{},{}'.format(long, lat, alt)
        ET.SubElement(punto, 'altitudeMode').text = modoAltitud

        estilo = ET.SubElement(pm, 'Style')
        icono = ET.SubElement(estilo, 'IconStyle')
        ET.SubElement(icono, 'color').text = color

    def addLineString(self, nombre, extrude, tesela,
                      listaCoordenadas, modoAltitud, color, ancho):
        """
        Añade un elemento <Placemark> con una línea <LineString>
        """
        ET.SubElement(self.doc, 'name').text = nombre

        pm = ET.SubElement(self.doc, 'Placemark')
        ls = ET.SubElement(pm, 'LineString')

        ET.SubElement(ls, 'extrude').text = extrude
        ET.SubElement(ls, 'tessellation').text = tesela
        ET.SubElement(ls, 'coordinates').text = listaCoordenadas
        ET.SubElement(ls, 'altitudeMode').text = modoAltitud

        estilo = ET.SubElement(pm, 'Style')
        linea = ET.SubElement(estilo, 'LineStyle')
        ET.SubElement(linea, 'color').text = color
        ET.SubElement(linea, 'width').text = ancho

    def escribir(self, nombreArchivoKML):
        """
        Escribe el archivo KML con declaración y codificación
        """
        arbol = ET.ElementTree(self.raiz)
        ET.indent(arbol)

        arbol.write(
            nombreArchivoKML,
            encoding='utf-8',
            xml_declaration=True
        )

    def ver(self):
        """
        Muestra el archivo KML. Se utiliza para depurar
        """
        print("\nElemento raiz = ", self.raiz.tag)

        if self.raiz.text != None:
            print("Contenido = ", self.raiz.text.strip('\n'))
        else:
            print("Contenido = ", self.raiz.text)

        print("Atributos = ", self.raiz.attrib)

        for hijo in self.raiz.findall('.//'):
            print("\nElemento = ", hijo.tag)

            if hijo.text != None:
                print("Contenido = ", hijo.text.strip('\n'))
            else:
                print("Contenido = ", hijo.text)

            print("Atributos = ", hijo.attrib)


class Xml2Kml(object):

    """
    Lee el archivo XML de la etapa mediante XPath
    y genera un archivo KML.
    """

    def __init__(self):
        """
        Inicializa el árbol DOM y el espacio de nombres
        """
        self.nombreXML = "etapaEsquema.xml"
        self.nombreKML = "etapa.kml"

        self.namespaces = {
            'uniovi': 'http://www.uniovi.es'
        }

        try:
            self.arbol = ET.parse(self.nombreXML)
        except IOError:
            print('No se encuentra el archivo ', self.nombreXML)
            exit()
        except ET.ParseError:
            print(
                "Error procesando el archivo XML = ",
                self.nombreXML
            )
            exit()

        self.raiz = self.arbol.getroot()
        self.nuevoKML = Kml()

    def obtenerCoordenadas(self, elemento):
        """
        Obtiene las coordenadas de un elemento mediante XPath.
        """
        longitud = elemento.find(
            'uniovi:longitud',
            self.namespaces
        ).text

        latitud = elemento.find(
            'uniovi:latitud',
            self.namespaces
        ).text

        altitud = elemento.find(
            'uniovi:altitud',
            self.namespaces
        ).text

        return longitud, latitud, altitud

    def obtenerSalida(self):
        """
        Obtiene la salida y la añade al archivo KML.
        """
        salida = self.raiz.find(
            './/uniovi:salida',
            self.namespaces
        )

        longitud, latitud, altitud = \
            self.obtenerCoordenadas(salida)

        lugar = salida.find(
            'uniovi:lugar',
            self.namespaces
        ).text

        self.nuevoKML.addPlacemark(
            'Salida',
            lugar,
            longitud,
            latitud,
            altitud,
            'absolute',
            '#ff0000ff'
        )

        return longitud, latitud, altitud

    def obtenerMeta(self):
        """
        Obtiene la meta y la añade al archivo KML.
        """
        meta = self.raiz.find(
            './/uniovi:meta',
            self.namespaces
        )

        longitud, latitud, altitud = \
            self.obtenerCoordenadas(meta)

        lugar = meta.find(
            'uniovi:lugar',
            self.namespaces
        ).text

        self.nuevoKML.addPlacemark(
            'Meta',
            lugar,
            longitud,
            latitud,
            altitud,
            'absolute',
            '#ff0000ff'
        )

        return longitud, latitud, altitud

    def obtenerHitos(self):
        """
        Obtiene los hitos y los añade al archivo KML.
        """
        hitos = self.raiz.findall(
            './/uniovi:hito',
            self.namespaces
        )

        for hito in hitos:
            tipo = hito.find(
                'uniovi:tipo',
                self.namespaces
            ).text

            print("Hito:", tipo)

            longitud, latitud, altitud = \
                self.obtenerCoordenadas(hito)

            distancia = hito.find(
                'uniovi:distancia',
                self.namespaces
            ).text

            if tipo == 'sprint intermedio':
                color = '#FFFF0000'
            else:
                color = '#FF00FF00'

            self.nuevoKML.addPlacemark(
                tipo,
                'Distancia: ' + distancia + ' km',
                longitud,
                latitud,
                altitud,
                'absolute',
                color
            )

    def obtenerPuntosAnonimos(self):
        """
        Obtiene los puntos y los añade al archivo KML.
        """
        puntos = self.raiz.findall(
            './/uniovi:punto',
            self.namespaces
        )

        puntos = puntos[:30]

        for punto in puntos:
            longitud, latitud, altitud = \
                self.obtenerCoordenadas(punto)

            distancia = punto.find(
                'uniovi:distancia',
                self.namespaces
            ).text

            nombre = punto.find(
                'uniovi:nombre',
                self.namespaces
            )

            if nombre is not None:
                nombre = nombre.text
            else:
                nombre = ''

            self.nuevoKML.addPlacemark(
                nombre,
                'Distancia: ' + distancia + ' km',
                longitud,
                latitud,
                altitud,
                'absolute',
                '#ff00ffff'
            )

    def obtenerCoordenadasRuta(self):
        """
        Obtiene las coordenadas de salida, puntos, hitos y meta
        y las ordena según la distancia recorrida.
        """
        elementos = []

        # Salida
        salida = self.raiz.find(
            './/uniovi:salida',
            self.namespaces
        )

        longitud, latitud, altitud = \
            self.obtenerCoordenadas(salida)

        elementos.append(
            (0.0, longitud, latitud, altitud)
        )

        # Puntos
        puntos = self.raiz.findall(
            './/uniovi:punto',
            self.namespaces
        )

        puntos = puntos[:30]

        for punto in puntos:
            longitud, latitud, altitud = \
                self.obtenerCoordenadas(punto)

            distancia = float(
                punto.find(
                    'uniovi:distancia',
                    self.namespaces
                ).text
            )

            elementos.append(
                (distancia, longitud, latitud, altitud)
            )

        # Hitos
        hitos = self.raiz.findall(
            './/uniovi:hito',
            self.namespaces
        )

        for hito in hitos:
            longitud, latitud, altitud = \
                self.obtenerCoordenadas(hito)

            distancia = float(
                hito.find(
                    'uniovi:distancia',
                    self.namespaces
                ).text
            )

            elementos.append(
                (distancia, longitud, latitud, altitud)
            )

        # Meta
        meta = self.raiz.find(
            './/uniovi:meta',
            self.namespaces
        )

        longitud, latitud, altitud = \
            self.obtenerCoordenadas(meta)

        distanciaMeta = float(
            self.raiz.find(
                './/uniovi:kilometros',
                self.namespaces
            ).text
        )

        elementos.append(
            (distanciaMeta, longitud, latitud, altitud)
        )

        # Ordenar por distancia
        elementos.sort(key=lambda elemento: elemento[0])

        listaCoordenadas = ""

        for distancia, longitud, latitud, altitud in elementos:
            listaCoordenadas += (
                longitud + ',' +
                latitud + ',' +
                altitud + '\n'
            )

        return listaCoordenadas

    def crearLinea(self, listaCoordenadas):
        """
        Crea la línea que representa el recorrido de la etapa.
        """
        self.nuevoKML.addLineString(
            "Etapa Vera-Calar Alto",
            "1",
            "1",
            listaCoordenadas,
            "clampToGround",
            "#ff0000ff",
            "5"
        )

    def generarKML(self):
        # Añade los puntos como marcadores
        self.obtenerPuntosAnonimos()

        # Añade la salida como marcador
        self.obtenerSalida()

        # Añade los hitos como marcadores
        self.obtenerHitos()

        # Añade la meta como marcador
        self.obtenerMeta()

        # Obtiene todas las coordenadas del recorrido
        listaCoordenadas = self.obtenerCoordenadasRuta()

        # Crea la línea roja
        self.crearLinea(listaCoordenadas)

    def escribirKML(self):
        """
        Escribe el archivo etapa.kml.
        """
        self.nuevoKML.escribir(self.nombreKML)

        print(
            "Creado el archivo: ",
            self.nombreKML
        )

    def main(self):
        """
        Método principal del programa.
        """
        print(Xml2Kml.__doc__)

        self.generarKML()
        self.escribirKML()


if __name__ == "__main__":
    programa = Xml2Kml()
    programa.main()