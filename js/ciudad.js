

class Ciudad {

    #nombre;
    #pais;
    #gentilicio;
    #poblacion;
    #coordenadas;
    #meteorologia;



    constructor(nombre, pais, gentilicio) {
        this.#nombre = nombre;
        this.#pais = pais;
        this.#gentilicio = gentilicio;
    }

    rellenarAtributos(poblacion, coordenadas) {
        this.#poblacion = poblacion;
        this.#coordenadas = coordenadas;
    }

    getCiudad() {
        return this.#nombre;
    }

    getPais() {
        return this.#pais;
    }

    getInformacionSecundaria() {
        return "<ul>" +
            "<li>Gentilicio: " + this.#gentilicio + "</li>" +
            "<li>Población: " + this.#poblacion + "</li>" +
            "</ul>";
    }

    escribeCoordenadas() {
        const seccion = document.querySelector("main section");

        const parrafo = document.createElement("p");
        parrafo.textContent = "Coordenadas: " + this.#coordenadas;

        seccion.appendChild(parrafo);
    }

    getMeteorologia() {
        var coordenadas = this.#coordenadas.split(",");

        $.ajax({
            dataType: "xml",
            url: "https://api.openweathermap.org/data/2.5/weather",
            method: "GET",
            data: {
                lat: coordenadas[1].trim(),
                lon: coordenadas[0].trim(),
                appid: "c42f88dafcaf5c4ef3cc9a8fa053b707",
                mode: "xml",
                lang: "es",
                units: "metric"
            }
        }).done((datos) => {
            this.procesarXML(datos);
            this.mostrarMeteorologia();
        });
    }

    procesarXML(datos) {

        this.#meteorologia = {
            temperatura: $("temperature", datos).attr("value"),
            sensacion: $("feels_like", datos).attr("value"),
            humedad: $("humidity", datos).attr("value"),
            presion: $("pressure", datos).attr("value"),
            velocidad: $("speed", datos).attr("value"),
            direccion: $("direction", datos).attr("name"),
            amanecer: this.formatearHora($("sun", datos).attr("rise")),
            anochecer: this.formatearHora($("sun", datos).attr("set")),
            icono: $("weather", datos).attr("icon"),
            descripcion: $("weather", datos).attr("value")
        };


    }

    formatearHora(fechaUTC) {
        return new Date(fechaUTC + "Z").toLocaleTimeString("es-ES", {
            hour: "2-digit",
            minute: "2-digit",
            timeZone: "Europe/Madrid"
        });
    }

    mostrarMeteorologia() {

        var seccion = $("<section></section>");

        var fecha = new Date();

        var dia = String(fecha.getDate()).padStart(2, "0");
        var mes = String(fecha.getMonth() + 1).padStart(2, "0");
        var anio = fecha.getFullYear();

        var encabezado = $("<h3></h3>");
        encabezado.text("El tiempo meteorológico hoy (" + dia + "/" + mes + "/" + anio + ")");

        var imagen = $("<img>");

        imagen.attr("src", "https://openweathermap.org/img/wn/" + this.#meteorologia.icono + "@2x.png");
        imagen.attr("alt", this.#meteorologia.descripcion);

        var lista = $("<ul></ul>");

        lista.append($("<li></li>").text("Temperatura: " + this.#meteorologia.temperatura + " ºC"));
        lista.append($("<li></li>").text("Sensación térmica: " + this.#meteorologia.sensacion + " ºC"));
        lista.append($("<li></li>").text("Humedad: " + this.#meteorologia.humedad + " %"));
        lista.append($("<li></li>").text("Presión atmosférica: " + this.#meteorologia.presion + " hPa"));
        lista.append($("<li></li>").text("Velocidad del viento: " + this.#meteorologia.velocidad + " m/s"));
        lista.append($("<li></li>").text("Dirección del viento: " + this.#meteorologia.direccion));
        lista.append($("<li></li>").text("Amanecer: " + this.#meteorologia.amanecer));
        lista.append($("<li></li>").text("Puesta de sol: " + this.#meteorologia.anochecer));

        seccion.append(encabezado);
        seccion.append(imagen);
        seccion.append(lista);

        $("main").append(seccion);


    }





}

const section = document.createElement("section");

const ciudad = new Ciudad("Vera", "España", "Veratenses");
ciudad.rellenarAtributos("20193", "-1.890908, 37.257194, 96");

const h3 = document.createElement("h3");
h3.textContent = ciudad.getCiudad() + " (" + ciudad.getPais() + ")";
section.appendChild(h3);
// Información secundaria
section.insertAdjacentHTML("beforeend", ciudad.getInformacionSecundaria());



const encabezado = document.querySelector("h2");

encabezado.insertAdjacentElement("afterend", section);

ciudad.escribeCoordenadas();

ciudad.getMeteorologia();