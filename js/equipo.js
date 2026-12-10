class Ciclista {

    #nombre;
    #apellidos;
    #dorsal;
    #fechaNacimiento;
    #nacionalidad;

    constructor(nombre, apellidos, dorsal, fechaNacimiento, nacionalidad) {
        this.#nombre = nombre;
        this.#apellidos = apellidos;
        this.#dorsal = dorsal;
        this.#fechaNacimiento = fechaNacimiento;
        this.#nacionalidad = nacionalidad;
    }

    getNombreCompleto() {
        return this.#nombre + " - " + this.#apellidos;
    }

    getDorsal() {
        return this.#dorsal;
    }

    getInformacionAdicional() {
        return this.#fechaNacimiento + ", " + this.#nacionalidad;
    }


}


class Equipo {
    #nombre;
    #uci;
    #pais;
    #nombreDirector;
    #categoria;
    #direccionWeb;
    #alineacion = [];

    constructor(nombre, uci, pais) {
        this.#nombre = nombre;
        this.#uci = uci;
        this.#pais = pais;
    }

    rellenarAtributos(nombreDirector, categoria, direccionWeb) {
        this.#nombreDirector = nombreDirector;
        this.#categoria = categoria;
        this.#direccionWeb = direccionWeb;
    }

    datosBasicos() {
        return "Nombre del Equipo: " + this.#nombre + " Codigo UCI: " + this.#uci;
    }

    getPais() {
        return this.#pais;
    }

    getInformacionSecundaria() {
        return "<ul>" +
            "<li>Director: " + this.#nombreDirector + "</li>" +
            "<li>Categoria: " + this.#categoria + "</li>" +
            "</ul>";
    }

    getPaginaWeb() {
        const section = document.querySelector("section");

        const parrafo = document.createElement("p");
        const enlace = document.createElement("a");
        enlace.href = this.#direccionWeb;
        enlace.textContent = "Ficha del equipo en La Vuelta";
        parrafo.appendChild(enlace);

        section.appendChild(parrafo);
    }

    async leerEquipo() {

        fetch("js/lavuelta.json")
            .then(datos => datos.json())
            .then(datos => {

                const equipoEncontrado = datos.equipos.find(
                    equipo => equipo.codigo_uci === this.#uci
                );

                this.alinearCiclistas(equipoEncontrado.corredores);

            });


    }

    alinearCiclistas(corredores) {

        corredores.forEach(element => {
            const ci = new Ciclista(
                element.nombre,
                element.apellidos,
                element.dorsal,
                element.fecha_nacimiento,
                element.nacionalidad
            );

            this.#alineacion.push(ci);

        });
        this.mostrarAlineacion(this.#alineacion);

    }

    mostrarAlineacion(alineacion) {

        const section = document.querySelector("main section:last-of-type");

        alineacion.sort((a, b) => a.getDorsal() - b.getDorsal());

        alineacion.forEach(ciclista => {

            const article = document.createElement("article");

            const h4 = document.createElement("h4");
            h4.textContent = ciclista.getNombreCompleto();

            const img = document.createElement("img");
            img.src = "multimedia/icono.png";
            img.alt = "Icono genérico de un ciclista";
            img.width = 128;
            img.height = 128;

            const pDorsal = document.createElement("p");
            pDorsal.textContent = ciclista.getDorsal();

            const pInformacion = document.createElement("p");
            pInformacion.textContent = ciclista.getInformacionAdicional();

            article.appendChild(h4);
            article.appendChild(img);
            article.appendChild(pDorsal);
            article.appendChild(pInformacion);

            section.appendChild(article);

        });

    }

}

const section = document.createElement("section");

const equipo = new Equipo("GROUPAMA-FDJ UNITED", "GFC", "Francia");
equipo.rellenarAtributos("Bricaud Thierry", "UCI WorldTeam", "https://www.lavuelta.es/es/equipo/GFC/groupama-fdj-united");


const h3 = document.createElement("h3");
h3.textContent = equipo.datosBasicos() + " - " + equipo.getPais();
section.appendChild(h3);
// Información secundaria
section.insertAdjacentHTML("beforeend", equipo.getInformacionSecundaria());



const encabezado = document.querySelector("h2");

encabezado.insertAdjacentElement("afterend", section);

equipo.getPaginaWeb();
equipo.leerEquipo();