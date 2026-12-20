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

    def addTextVertical(self, texto, x, y, tamano, color,
                        ancla="start", halo=False):
        """
        Añade un texto escrito en vertical (de abajo hacia arriba).
        Con halo=True se dibuja un contorno blanco alrededor
        de las letras para que se lean sobre las líneas.
        """
        atributos = {
            'x': str(x),
            'y': str(y),
            'font-family': 'Arial',
            'font-size': str(tamano),
            'fill': color,
            'text-anchor': ancla,
            'transform': 'rotate(-90 {}, {})'.format(x, y)
        }

        if halo:
            # Copia en blanco con contorno grueso debajo del texto
            contorno = dict(atributos)
            contorno['fill'] = '#ffffff'
            contorno['stroke'] = '#ffffff'
            contorno['stroke-width'] = '3'
            contorno['stroke-linejoin'] = 'round'

            elemento = ET.SubElement(self.raiz, 'text', contorno)
            elemento.text = str(texto)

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

    # Colores de las etiquetas
    COLOR_TEXTO = '#222222'
    COLOR_SPRINT = '#1565c0'
    COLOR_PUERTO = '#2e7d32'
    COLOR_CONECTOR = '#999999'

    # Tamaño del texto de las etiquetas verticales
    TAMANO_ETIQUETA = 11

    # Separación mínima (px) entre dos etiquetas de un mismo carril
    SEPARACION_ETIQUETAS = 14

    def __init__(self):
        self.nombreXML = "etapaEsquema.xml"
        self.nombreSVG = "altimetria.svg"
        self.namespaces = {'uniovi': 'http://www.uniovi.es'}

        try:
            self.arbol = ET.parse(self.nombreXML)
        except IOError:
            raise IOError(
                "No se encuentra el archivo " + self.nombreXML
            )
        except ET.ParseError:
            raise ET.ParseError(
                "Error procesando el archivo " + self.nombreXML
            )

        self.raiz = self.arbol.getroot()

        # Dimensiones del gráfico
        self.ancho = 1200
        self.anchoGrafico = 1020
        self.altoGrafico = 420

        self.margenIzquierdo = 100
        self.margenInferior = 95

        # Se calcula al conocer cuántas etiquetas hay que colocar
        self.margenSuperior = 0
        self.svg = None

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

    def obtenerNumero(self, elemento, ruta):
        """Devuelve como número el texto del hijo indicado."""
        return float(self.obtenerTexto(elemento, ruta))

    def obtenerElementoSalida(self):
        """Obtiene el elemento salida."""
        return self.raiz.find('.//uniovi:salida', self.namespaces)

    def obtenerElementoMeta(self):
        """Obtiene el elemento meta."""
        return self.raiz.find('.//uniovi:meta', self.namespaces)

    def obtenerElementosPuntos(self):
        """Obtiene la lista de puntos anónimos."""
        return self.raiz.findall(
            './/uniovi:puntosAnonimos/uniovi:punto', self.namespaces
        )

    def obtenerElementosHitos(self):
        """Obtiene la lista de hitos (puertos y sprints)."""
        return self.raiz.findall(
            './/uniovi:hitos/uniovi:hito', self.namespaces
        )

    def obtenerKilometros(self):
        """Obtiene la longitud total de la etapa (km)."""
        return self.obtenerNumero(self.raiz, './/uniovi:kilometros')

    def obtenerTitulo(self):
        """Construye el título a partir de los datos de la etapa."""
        numero = self.obtenerTexto(self.raiz, './uniovi:numero')
        nombre = self.obtenerTexto(self.raiz, './uniovi:nombre')

        return "Perfil de altimetría - Etapa {}: {}".format(
            numero, nombre
        )

    def obtenerDistancia(self, dato):
        """
        Devuelve la distancia (primer valor) de una tupla.
        Se usa como clave para ordenar los datos por distancia.
        """
        return dato[0]

    def obtenerCoordenadasAltimetria(self):
        """Obtiene por XPath las distancias y altitudes."""

        datos = []

        # Salida: distancia 0 km
        datos.append((
            0.0,
            self.obtenerNumero(
                self.obtenerElementoSalida(), 'uniovi:altitud'
            )
        ))

        # Puntos anónimos y hitos
        for elemento in (
            self.obtenerElementosPuntos() + self.obtenerElementosHitos()
        ):
            datos.append((
                self.obtenerNumero(elemento, 'uniovi:distancia'),
                self.obtenerNumero(elemento, 'uniovi:altitud')
            ))

        # Meta: distancia total de la etapa
        datos.append((
            self.obtenerKilometros(),
            self.obtenerNumero(
                self.obtenerElementoMeta(), 'uniovi:altitud'
            )
        ))

        # Ordenar todos los datos por distancia
        datos.sort(key=self.obtenerDistancia)

        return datos

    def obtenerEtiquetas(self):
        """
        Obtiene los elementos que llevan etiqueta en el gráfico.
        Devuelve una lista de tuplas (distancia, altitud, texto, color)
        ordenada por distancia.
        """
        etiquetas = []

        # Salida
        salida = self.obtenerElementoSalida()
        lugar = self.obtenerTexto(salida, 'uniovi:lugar')
        etiquetas.append((
            0.0,
            self.obtenerNumero(salida, 'uniovi:altitud'),
            lugar.split(' - ')[0],
            self.COLOR_TEXTO
        ))

        # Puntos anónimos que tienen nombre
        for punto in self.obtenerElementosPuntos():
            nombre = self.obtenerTexto(punto, 'uniovi:nombre')

            if nombre is None:
                continue

            etiquetas.append((
                self.obtenerNumero(punto, 'uniovi:distancia'),
                self.obtenerNumero(punto, 'uniovi:altitud'),
                nombre,
                self.COLOR_TEXTO
            ))

        # Hitos: sprints en azul y puertos en verde
        for hito in self.obtenerElementosHitos():
            tipo = self.obtenerTexto(hito, 'uniovi:tipo')

            if tipo.startswith('sprint'):
                color = self.COLOR_SPRINT
            else:
                color = self.COLOR_PUERTO

            etiquetas.append((
                self.obtenerNumero(hito, 'uniovi:distancia'),
                self.obtenerNumero(hito, 'uniovi:altitud'),
                tipo,
                color
            ))

        # Meta
        meta = self.obtenerElementoMeta()
        etiquetas.append((
            self.obtenerKilometros(),
            self.obtenerNumero(meta, 'uniovi:altitud'),
            self.obtenerTexto(meta, 'uniovi:lugar'),
            self.COLOR_TEXTO
        ))

        etiquetas.sort(key=self.obtenerDistancia)

        return etiquetas

    # ------------------------------------------------------------------
    # Cambio de coordenadas (kilómetros y metros a píxeles)
    # ------------------------------------------------------------------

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

    # ------------------------------------------------------------------
    # Colocación de las etiquetas verticales sin que se solapen
    # ------------------------------------------------------------------

    def estimarLongitud(self, texto):
        """Estima la longitud en píxeles de un texto."""
        return len(texto) * self.TAMANO_ETIQUETA * 0.5

    def asignarCarriles(self, etiquetas, distanciaMaxima):
        """
        Reparte las etiquetas en carriles. Una etiqueta pasa al
        carril siguiente si quedaría pegada a otra del mismo carril.
        Devuelve la lista de carriles (uno por etiqueta) y la
        altura que necesita cada carril.
        """
        ultimaX = []
        carriles = []
        alturas = []

        for distancia, altitud, texto, color in etiquetas:
            x = self.convertirX(distancia, distanciaMaxima)
            carril = 0

            while (
                carril < len(ultimaX)
                and x - ultimaX[carril] < self.SEPARACION_ETIQUETAS
            ):
                carril += 1

            if carril == len(ultimaX):
                ultimaX.append(x)
                alturas.append(0)
            else:
                ultimaX[carril] = x

            alturas[carril] = max(
                alturas[carril], self.estimarLongitud(texto)
            )
            carriles.append(carril)

        return carriles, alturas

    def calcularBasesCarriles(self, alturas):
        """
        Calcula el margen superior del gráfico y la coordenada
        vertical donde empieza el texto de cada carril.
        """
        separacionCarriles = 10
        separacionGrafico = 12
        margenTitulo = 55

        self.margenSuperior = (
            margenTitulo + sum(alturas)
            + separacionCarriles * (len(alturas) - 1)
            + separacionGrafico
        )

        bases = []
        base = self.margenSuperior - separacionGrafico

        for altura in alturas:
            bases.append(base)
            base = base - altura - separacionCarriles

        return bases

    def dibujarEtiquetas(self, etiquetas, carriles, bases,
                         distanciaMaxima, altitudMaxima):
        """Dibuja las etiquetas verticales con su línea de unión."""

        posiciones = []

        # Primero las líneas, para que queden debajo de los textos
        for etiqueta, carril in zip(etiquetas, carriles):
            distancia, altitud, texto, color = etiqueta

            x = self.convertirX(distancia, distanciaMaxima)
            yPunto = self.convertirY(altitud, altitudMaxima)
            yBase = bases[carril]

            self.svg.addLine(
                x, yBase + 3, x, yPunto, self.COLOR_CONECTOR, 1
            )
            posiciones.append((x, yBase))

        # Después los textos
        for etiqueta, posicion in zip(etiquetas, posiciones):
            texto = etiqueta[2]
            color = etiqueta[3]
            x, yBase = posicion

            self.svg.addTextVertical(
                texto, x - 3, yBase,
                self.TAMANO_ETIQUETA, color, halo=True
            )

    # ------------------------------------------------------------------
    # Dibujo del gráfico
    # ------------------------------------------------------------------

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

        # Títulos de los ejes
        self.svg.addText(
            "Distancia (km)",
            xInicio + self.anchoGrafico / 2,
            yFin + 60, 16, '#222222'
        )

        self.svg.addTextVertical(
            "Altitud (m)",
            30, yInicio + self.altoGrafico / 2,
            15, '#222222', ancla="middle"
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

    def generarSVG(self):
        """Genera el perfil completo de altimetría."""

        datos = self.obtenerCoordenadasAltimetria()
        etiquetas = self.obtenerEtiquetas()

        distanciaMaxima = max(dato[0] for dato in datos)
        altitudRealMaxima = max(dato[1] for dato in datos)

        # Redondear la escala vertical al siguiente múltiplo de 500
        altitudMaxima = (
            int(altitudRealMaxima / 500) + 1
        ) * 500

        # Colocar las etiquetas y calcular el alto del dibujo
        carriles, alturas = self.asignarCarriles(
            etiquetas, distanciaMaxima
        )
        bases = self.calcularBasesCarriles(alturas)

        alto = int(
            self.margenSuperior + self.altoGrafico
            + self.margenInferior
        )
        self.svg = Svg(self.ancho, alto)

        self.svg.addText(
            self.obtenerTitulo(),
            self.ancho / 2, 32, 23, '#222222',
            negrita=True
        )

        self.dibujarPerfil(datos, distanciaMaxima, altitudMaxima)
        self.dibujarEjes(distanciaMaxima, altitudMaxima)
        self.dibujarEtiquetas(
            etiquetas, carriles, bases,
            distanciaMaxima, altitudMaxima
        )

        self.svg.escribir(self.nombreSVG)
        print("Creado el archivo:", self.nombreSVG)

    def main(self):
        """Método principal."""
        self.generarSVG()


if __name__ == "__main__":
    try:
        programa = Xml2Altimetria()
        programa.main()
    except (IOError, ET.ParseError) as error:
        print(error)