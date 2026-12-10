class Etapa {


    #xml;

    constructor() {

        const input = document.querySelector('input[type="file"]');
        input.addEventListener("change", (event) => this.cargarArchivo(event));

    }

    cargarArchivo(event) {

        const archivo = event.target.files[0]

        if (!archivo) {
            console.error("No se ha seleccionado ningún archivo. Elige uno.", "error");
            return;
        }

        var tipoXml = /xml.*/;

        if (archivo.type.match(tipoXml)) {
            const lector = new FileReader();

            lector.onload = (event) => {
                this.#xml = event.target.result;
                this.procesarXML();
            };

            lector.readAsText(archivo);
        }


    }

    procesarXML() {

        const xmlDoc = $.parseXML(this.#xml);

        const nombre = $(xmlDoc).find("nombre").first().text();
        const numero = $(xmlDoc).find("numero").text();
        const kilometros = $(xmlDoc).find("kilometros").text();
        const fecha = $(xmlDoc).find("fecha").text();
        const velocidadMedia = $(xmlDoc).find("velocidadMedia").text();
        const desnivel = $(xmlDoc).find("desnivel").text();
        const tipo = $(xmlDoc).find("tipo").first().text();

        const horas = $(xmlDoc).find("tiempo horas").text();
        const minutos = $(xmlDoc).find("tiempo minutos").text();
        const segundos = $(xmlDoc).find("tiempo segundos").text();

        const salidaLugar = $(xmlDoc).find("salida lugar").text();
        const salidaLongitud = $(xmlDoc).find("salida longitud").text();
        const salidaLatitud = $(xmlDoc).find("salida latitud").text();
        const salidaAltitud = $(xmlDoc).find("salida altitud").text();

        const metaLugar = $(xmlDoc).find("meta lugar").text();
        const metaLongitud = $(xmlDoc).find("meta longitud").text();
        const metaLatitud = $(xmlDoc).find("meta latitud").text();
        const metaAltitud = $(xmlDoc).find("meta altitud").text();

        const referencias = [];

        $(xmlDoc).find("referencias referencia").each(function () {
            referencias.push($(this).text());
        });

        const fotografias = [];

        $(xmlDoc).find("fotografias foto").each(function () {
            fotografias.push($(this).text());
        });

        const videos = [];

        $(xmlDoc).find("videos video").each(function () {
            videos.push($(this).text());
        });

        const audios = [];

        $(xmlDoc).find("sonidos sonido").each(function () {
            audios.push($(this).text());
        });

        const hitos = [];

        $(xmlDoc).find("hitos hito").each(function () {

            const hito = {
                tipo: $(this).find("tipo").text(),
                longitud: $(this).find("longitud").text(),
                latitud: $(this).find("latitud").text(),
                altitud: $(this).find("altitud").text(),
                distancia: $(this).find("distancia").text()
            };

            hitos.push(hito);

        });

        const puntos = [];

        $(xmlDoc).find("puntosAnonimos punto").each(function () {

            const punto = {
                nombre: $(this).find("nombre").text(),
                longitud: $(this).find("longitud").text(),
                latitud: $(this).find("latitud").text(),
                altitud: $(this).find("altitud").text(),
                distancia: $(this).find("distancia").text()
            };

            puntos.push(punto);

        });

        const clasificacionEtapa = [];

        $(xmlDoc).find("primerosClasificados").children().each(function () {

            const clasificado = {
                posicion: this.tagName,
                nombre: $(this).find("nombre").text(),
                diferencia: $(this).find("diferenciaTiempo").text()
            };

            clasificacionEtapa.push(clasificado);

        });

        const clasificacionGeneral = [];

        $(xmlDoc).find("clasificacionGeneral").children().each(function () {

            const clasificado = {
                posicion: this.tagName,
                nombre: $(this).find("nombre").text(),
                diferencia: $(this).find("diferenciaTiempo").text()
            };

            clasificacionGeneral.push(clasificado);

        });

        const clasificacionEquipos = [];

        $(xmlDoc).find("equipos").children().each(function () {

            const clasificado = {
                posicion: this.tagName,
                nombre: $(this).find("nombre").text(),
                diferencia: $(this).find("diferenciaTiempo").text()
            };

            clasificacionEquipos.push(clasificado);

        });

        this.actualizarTitulo(numero, salidaLugar, metaLugar, fecha);
        this.generarInformacionGeneral(kilometros, desnivel, salidaLongitud,
            salidaLatitud,
            salidaAltitud,
            metaLongitud,
            metaLatitud,
            metaAltitud,
            horas,
            minutos,
            segundos,
            referencias
        );
        this.generarClasificaciones(clasificacionEtapa, clasificacionGeneral, clasificacionEquipos);
        this.generarMultimedia(fotografias, videos, audios);
        this.generarAltimetria();
        this.limpiarSelector();
        const cargadorKML = new CargadorKML();
        cargadorKML.leerArchivoKML();

    }

    actualizarTitulo(numero, salidaLugar, metaLugar, fecha) {

        const h2 = document.querySelector("h2");
        h2.textContent = "Etapa " + numero + ": " + salidaLugar + " a " + metaLugar + " (" + fecha + ")";
    }

    generarInformacionGeneral(kilometros, desnivel, salidaLongitud, salidaLatitud, salidaAltitud, metaLongitud,
        metaLatitud, metaAltitud, horas, minutos, segundos, referencias) {


        var seccion = $("<section></section>");
        var h3 = $("<h3></h3>");
        var lista = $("<ul></ul>");

        h3.text("Datos");

        seccion.append(h3);

        lista.append($("<li></li>").text(kilometros + " km"));
        lista.append($("<li></li>").text(desnivel + " m"));
        lista.append($("<li></li>").text("Salida: " + salidaLongitud + "' " + salidaLatitud + "'' " + salidaAltitud + "s"));
        lista.append($("<li></li>").text("Meta: " + metaLongitud + "' " + metaLatitud + "'' " + metaAltitud + "s"));
        lista.append($("<li></li>").text("Tiempo ganador: " + horas + " h " + minutos + " min " + segundos + " s "));
        seccion.append(lista);

        var h4 = $("<h4></h4>");
        h4.text("Referencias");

        var listaEnlaces = $("<ul></ul>");
        referencias.forEach(enlace => {
            listaEnlaces.append(
                $("<li></li>").append(
                    $("<a></a>")
                        .attr("href", enlace)
                        .attr("target", "_blank")
                        .text(enlace)
                )
            );
        });
        seccion.append(h4);
        seccion.append(listaEnlaces);
        $("h2").after(seccion);


    }

    generarClasificaciones(clasificacionEtapa, clasificacionGeneral, clasificacionEquipos) {

        var seccion = $("<section></section>");
        var h3 = $("<h3></h3>");

        h3.text("Clasificaciones");
        seccion.append(h3);

        //  etapa
        var h4Etapa = $("<h4></h4>");
        h4Etapa.text("Clasificación de la etapa");

        var listaEtapa = $("<ol></ol>");

        clasificacionEtapa.forEach(clasificado => {
            var elemento = $("<li></li>");
            elemento.text(clasificado.nombre + "  " + clasificado.diferencia);
            listaEtapa.append(elemento);
        });

        seccion.append(h4Etapa);
        seccion.append(listaEtapa);


        //  general
        var h4General = $("<h4></h4>");
        h4General.text("Clasificación general");

        var listaGeneral = $("<ol></ol>");

        clasificacionGeneral.forEach(clasificado => {
            var elemento = $("<li></li>");
            elemento.text(clasificado.nombre + "  " + clasificado.diferencia);
            listaGeneral.append(elemento);
        });

        seccion.append(h4General);
        seccion.append(listaGeneral);


        //  equipos
        var h4Equipos = $("<h4></h4>");
        h4Equipos.text("Clasificación de equipos");

        var listaEquipos = $("<ol></ol>");

        clasificacionEquipos.forEach(clasificado => {
            var elemento = $("<li></li>");
            elemento.text(clasificado.nombre + "  " + clasificado.diferencia);
            listaEquipos.append(elemento);
        });

        seccion.append(h4Equipos);
        seccion.append(listaEquipos);

        $("h2").nextAll("section").last().after(seccion);


    }

    generarMultimedia(fotografias, videos, audios) {

        var seccion = $("<section></section>");
        var h3 = $("<h3></h3>");

        h3.text("Multimedia")
        seccion.append(h3);

        // Fotos
        fotografias.forEach(foto => {
            var imagen = $("<img>");
            imagen.attr("src", foto);
            imagen.attr("alt", "Fotografía de la etapa");
            seccion.append(imagen);
        });

        // Videos
        videos.forEach(video => {
            var elementoVideo = $("<video></video>");
            elementoVideo.attr("src", video);
            elementoVideo.attr("controls", true);
            seccion.append(elementoVideo);
        });

        // Audios
        audios.forEach(audio => {
            var elementoAudio = $("<audio></audio>");
            elementoAudio.attr("src", audio);
            elementoAudio.attr("controls", true);
            seccion.append(elementoAudio);
        });

        $("h2").next("section").next("section").after(seccion);
    }

    generarAltimetria() {

        var seccion = $("<section></section>");
        var h3 = $("<h3></h3>");

        h3.text("Altimetria");
        seccion.append(h3);

        var imagen = $("<img>");
        imagen.attr("src", "xml/altimetria.svg");
        imagen.attr("alt", "Imagen de la altimetria de la etapa");
        seccion.append(imagen);
        $("h2").nextAll("section").last().after(seccion);
    }


    limpiarSelector() {
        $('label[for="archivoXML"]').remove();
        $('input[type="file"]').remove();
    }

}

class CargadorKML {

    #rutaKml;
    #xml;
    #puntos_kml = [];
    #salida;
    #lineString;

    constructor() {
        this.#rutaKml = "xml/etapa.kml"
    }

    leerArchivoKML() {

        fetch(this.#rutaKml)
            .then(contenido => contenido.text())
            .then(texto => {
                this.#xml = texto;
                this.procesarArchivoKML();
                this.insertarCapaKML();
            })
            .catch(error => {
                console.error("Error al leer el archivo KML:", error);
            });
    }

    procesarArchivoKML() {
        const xmlDoc = $.parseXML(
            this.#xml.replace('xmlns="http://www.opengis.net/kml/2.2"', "")
        );

        const placeMarks = $(xmlDoc).find("Placemark");
        this.#lineString = $(xmlDoc).find("LineString").first();

        placeMarks.each((indice, placeMark) => {

            const nombre = $(placeMark).find("name").text();
            const punto = $(placeMark).find("Point");

            if (nombre == "Salida") {
                this.#salida = punto;
            } else if (punto.length > 0) {
                this.#puntos_kml.push(punto);
            }

        });

    }

    insertarCapaKML() {

        const seccion = $("<section></section>");

        const h3 = $("<h3></h3>");
        h3.text("Mapa dinámico");

        const div = $("<div></div>");

        seccion.append(h3);
        seccion.append(div);

        $("h2").nextAll("section").last().after(seccion);

        // Crear el mapa Leaflet utilizando el div
        const coordenadasSalida = this.#salida.find("coordinates").text().trim().split(",");

        const longitud = Number(coordenadasSalida[0]);
        const latitud = Number(coordenadasSalida[1]);

        const mapa = L.map(div[0]).setView([latitud, longitud], 8);

        // Añadimos el mapa base de OpenStreetMap
        L.tileLayer("https://tile.openstreetmap.org/{z}/{x}/{y}.png", {
            attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>'
        }).addTo(mapa);

        // Colocamos un marcador en la salida
        L.marker([latitud, longitud])
            .addTo(mapa)
            .bindPopup("Salida de la etapa")
            .openPopup();

        // Obtenemos las coordenadas de los puntos
        const coordenadas = [];

        const puntos = this.#lineString.find("coordinates").text().trim().split(/\s+/);

        puntos.forEach(punto => {

            const valores = punto.split(",");

            const longitud = Number(valores[0]);
            const latitud = Number(valores[1]);

            coordenadas.push([latitud, longitud]);

        });

        // Dibujamos la línea del recorrido
        const recorrido = L.polyline(coordenadas, {
            color: "red",
            weight: 4
        }).addTo(mapa);

        // Ajustamos el zoom para mostrar todo el recorrido
        mapa.fitBounds(recorrido.getBounds());



    }


}
const etapa = new Etapa();