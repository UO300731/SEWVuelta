# xml2kml.py
# -*- coding: utf-8 -*-

"""
Genera un archivo KML a partir de un archivo XML
con la información de una etapa de La Vuelta.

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
        Añade un elemento <Placemark> con un punto <Point>.
        Orden de hijos según el esquema KML 2.2:
        name, description, Style y, después, la geometría.
        """
        pm = ET.SubElement(self.doc, 'Placemark')
        ET.SubElement(pm, 'name').text = nombre
        ET.SubElement(pm, 'description').text = descripcion

        estilo = ET.SubElement(pm, 'Style')
        icono = ET.SubElement(estilo, 'IconStyle')
        ET.SubElement(icono, 'color').text = color

        punto = ET.SubElement(pm, 'Point')
        ET.SubElement(punto, 'altitudeMode').text = modoAltitud
        ET.SubElement(punto, 'coordinates').text = \
            '{},{},{}'.format(long, lat, alt)

    def addLineString(self, nombre, extrude, tesela,
                      listaCoordenadas, modoAltitud, color, ancho):
        """
        Añade un elemento <Placemark> con una línea <LineString>.
        El nombre se coloca el primero dentro de <Document>.
        """
        titulo = ET.Element('name')
        titulo.text = nombre
        self.doc.insert(0, titulo)

        pm = ET.SubElement(self.doc, 'Placemark')

        estilo = ET.SubElement(pm, 'Style')
        linea = ET.SubElement(estilo, 'LineStyle')
        ET.SubElement(linea, 'color').text = color
        ET.SubElement(linea, 'width').text = ancho

        ls = ET.SubElement(pm, 'LineString')
        ET.SubElement(ls, 'extrude').text = extrude
        ET.SubElement(ls, 'tessellate').text = tesela
        ET.SubElement(ls, 'altitudeMode').text = modoAltitud
        ET.SubElement(ls, 'coordinates').text = listaCoordenadas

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

        if self.raiz.text is not None:
            print("Contenido = ", self.raiz.text.strip('\n'))
        else:
            print("Contenido = ", self.raiz.text)

        print("Atributos = ", self.raiz.attrib)

        for hijo in self.raiz.findall('.//'):
            print("\nElemento = ", hijo.tag)

            if hijo.text is not None:
                print("Contenido = ", hijo.text.strip('\n'))
            else:
                print("Contenido = ", hijo.text)

            print("Atributos = ", hijo.attrib)


class Xml2Kml(object):

    """
    Lee el archivo XML de la etapa mediante XPath
    y genera un archivo KML.
    """

    # Colores en formato KML aabbggrr (sin '#')
    COLOR_ROJO = 'ff0000ff'
    COLOR_VERDE = 'ff00ff00'
    COLOR_AZUL = 'ffff0000'
    COLOR_AMARILLO = 'ff00ffff'

    # Número máximo de puntos anónimos que se dibujan
    MAXIMO_PUNTOS = 30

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
            raise IOError(
                'No se encuentra el archivo ' + self.nombreXML
            )
        except ET.ParseError:
            raise ET.ParseError(
                'Error procesando el archivo XML = ' + self.nombreXML
            )

        self.raiz = self.arbol.getroot()
        self.nuevoKML = Kml()

    # ------------------------------------------------------------------
    # Lectura de datos del XML mediante expresiones XPath
    # ------------------------------------------------------------------

    def obtenerTexto(self, elemento, ruta):
        """
        Devuelve el texto del hijo indicado por la expresión XPath
        o None si ese hijo no existe.
        """
        hijo = elemento.find(ruta, self.namespaces)

        if hijo is None:
            return None

        return hijo.text

    def obtenerCoordenadas(self, elemento):
        """
        Obtiene las coordenadas de un elemento mediante XPath.
        """
        longitud = self.obtenerTexto(elemento, 'uniovi:longitud')
        latitud = self.obtenerTexto(elemento, 'uniovi:latitud')
        altitud = self.obtenerTexto(elemento, 'uniovi:altitud')

        return longitud, latitud, altitud

    def obtenerNombreEtapa(self):
        """
        Obtiene el nombre de la etapa.
        """
        return self.obtenerTexto(self.raiz, './uniovi:nombre')

    def obtenerKilometros(self):
        """
        Obtiene la longitud total de la etapa (km).
        """
        return float(
            self.obtenerTexto(self.raiz, './/uniovi:kilometros')
        )

    def obtenerElementoSalida(self):
        """
        Obtiene el elemento salida.
        """
        return self.raiz.find('.//uniovi:salida', self.namespaces)

    def obtenerElementoMeta(self):
        """
        Obtiene el elemento meta.
        """
        return self.raiz.find('.//uniovi:meta', self.namespaces)

    def obtenerElementosHitos(self):
        """
        Obtiene la lista de hitos.
        """
        return self.raiz.findall('.//uniovi:hito', self.namespaces)

    def obtenerElementosPuntos(self):
        """
        Obtiene la lista de puntos anónimos (máximo MAXIMO_PUNTOS).
        """
        puntos = self.raiz.findall('.//uniovi:punto', self.namespaces)

        return puntos[:self.MAXIMO_PUNTOS]

    def obtenerDistanciaElemento(self, elemento):
        """
        Obtiene la distancia (km) desde la salida de un punto o hito.
        """
        return float(
            self.obtenerTexto(elemento, 'uniovi:distancia')
        )

    def obtenerDistancia(self, elemento):
        """
        Devuelve la distancia de una tupla
        (distancia, longitud, latitud, altitud).
        Se usa como clave para ordenar la ruta.
        """
        return elemento[0]

    # ------------------------------------------------------------------
    # Marcadores (placemarks)
    # ------------------------------------------------------------------

    def obtenerSalida(self):
        """
        Obtiene la salida y la añade al archivo KML.
        """
        salida = self.obtenerElementoSalida()
        longitud, latitud, altitud = self.obtenerCoordenadas(salida)
        lugar = self.obtenerTexto(salida, 'uniovi:lugar')

        self.nuevoKML.addPlacemark(
            'Salida', lugar, longitud, latitud, altitud,
            'absolute', self.COLOR_ROJO
        )

    def obtenerMeta(self):
        """
        Obtiene la meta y la añade al archivo KML.
        """
        meta = self.obtenerElementoMeta()
        longitud, latitud, altitud = self.obtenerCoordenadas(meta)
        lugar = self.obtenerTexto(meta, 'uniovi:lugar')

        self.nuevoKML.addPlacemark(
            'Meta', lugar, longitud, latitud, altitud,
            'absolute', self.COLOR_ROJO
        )

    def obtenerHitos(self):
        """
        Obtiene los hitos y los añade al archivo KML.
        Los sprints en azul y los puertos de montaña en verde.
        """
        for hito in self.obtenerElementosHitos():
            tipo = self.obtenerTexto(hito, 'uniovi:tipo')
            longitud, latitud, altitud = self.obtenerCoordenadas(hito)
            distancia = self.obtenerTexto(hito, 'uniovi:distancia')

            if tipo.startswith('sprint'):
                color = self.COLOR_AZUL
            else:
                color = self.COLOR_VERDE

            self.nuevoKML.addPlacemark(
                tipo, 'Distancia: ' + distancia + ' km',
                longitud, latitud, altitud,
                'absolute', color
            )

    def obtenerPuntosAnonimos(self):
        """
        Obtiene los puntos anónimos y los añade al archivo KML.
        """
        for punto in self.obtenerElementosPuntos():
            longitud, latitud, altitud = self.obtenerCoordenadas(punto)
            distancia = self.obtenerTexto(punto, 'uniovi:distancia')
            nombre = self.obtenerTexto(punto, 'uniovi:nombre')

            if nombre is None:
                nombre = ''

            self.nuevoKML.addPlacemark(
                nombre, 'Distancia: ' + distancia + ' km',
                longitud, latitud, altitud,
                'absolute', self.COLOR_AMARILLO
            )

    # ------------------------------------------------------------------
    # Línea del recorrido
    # ------------------------------------------------------------------

    def obtenerCoordenadasRuta(self):
        """
        Obtiene las coordenadas de salida, puntos, hitos y meta
        y las ordena según la distancia recorrida.
        """
        elementos = []

        # Salida (distancia 0)
        longitud, latitud, altitud = self.obtenerCoordenadas(
            self.obtenerElementoSalida()
        )
        elementos.append((0.0, longitud, latitud, altitud))

        # Puntos anónimos y hitos
        for elemento in (
            self.obtenerElementosPuntos() + self.obtenerElementosHitos()
        ):
            longitud, latitud, altitud = self.obtenerCoordenadas(elemento)
            elementos.append((
                self.obtenerDistanciaElemento(elemento),
                longitud, latitud, altitud
            ))

        # Meta (distancia total de la etapa)
        longitud, latitud, altitud = self.obtenerCoordenadas(
            self.obtenerElementoMeta()
        )
        elementos.append(
            (self.obtenerKilometros(), longitud, latitud, altitud)
        )

        # Ordenar por distancia
        elementos.sort(key=self.obtenerDistancia)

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
        El nombre se lee del XML.
        """
        self.nuevoKML.addLineString(
            "Etapa " + self.obtenerNombreEtapa(),
            "1",
            "1",
            listaCoordenadas,
            "clampToGround",
            self.COLOR_ROJO,
            "5"
        )

    # ------------------------------------------------------------------
    # Generación y escritura
    # ------------------------------------------------------------------

    def generarKML(self):
        """
        Genera en memoria todos los elementos del archivo KML.
        """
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
    try:
        programa = Xml2Kml()
        programa.main()
    except (IOError, ET.ParseError) as error:
        print(error)