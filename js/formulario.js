class Formulario {
    #puntuacion;
    #dureza;
    #descripcion;
    #usuario;

    constructor() {
        this.#puntuacion = 0;

        const boton = document.querySelector('button[type="submit"]');

        boton.addEventListener("click", (event) => this.analizar(event));

        
    }

    analizar(event) {
        event.preventDefault();

        const form = event.target.closest("form");

        if (!form.reportValidity()) {
            return;
        }

        const numero = form.querySelector('[name="numeroEtapa"]').value;
        const fecha = form.querySelector('[name="fechaEtapa"]').value;
        const salida = form.querySelector('[name="salidaEtapa"]').value;
        const llegada = form.querySelector('[name="llegadaEtapa"]').value;
        const tipo = form.querySelector('input[name="tipoEtapa"]:checked')?.value;
        const hitos = form.querySelectorAll('input[name="hitos"]:checked');
        const longitud = form.querySelector('[name="longitud"]').value;
        const desnivel = form.querySelector('[name="desnivel"]').value;

        this.#dureza = form.querySelector('[name="dificultad"]').value;
        this.#descripcion = form.querySelector('[name="descripcion"]').value;
        this.#usuario = form.querySelector('[name="participante"]').value;

        this.#puntuacion = 0;

        if (Number(numero) === 12) this.#puntuacion++;
        if (fecha === "2026-09-03") this.#puntuacion++;
        if (salida === "Vera") this.#puntuacion++;
        if (llegada === "Calar Alto") this.#puntuacion++;
        if (tipo === "montaña") this.#puntuacion++;
        var aciertosHitos = 0;

        hitos.forEach(hito => {
            if (hito.value === "puertoMontaña" || hito.value === "sprintIntermedio") {
                aciertosHitos++;
            }
        });

        if (aciertosHitos === 2 && hitos.length === 2) {
            this.#puntuacion++;
        }

        if (Number(longitud) === 166.6) this.#puntuacion++;
        if (Number(desnivel) === 4568) this.#puntuacion++;


        this.calificar();
    }

    calificar() {
        const parrafo = document.createElement("p");

        parrafo.textContent = this.#usuario +
            " has obtenido " + this.#puntuacion +
            " puntos, la dureza que has asignado a la etapa es " +
            this.#dureza + " y tu descripción " +
            this.#descripcion;

        const form = document.querySelector("form");
        const resultadoAnterior = form.nextElementSibling;

        if (resultadoAnterior && resultadoAnterior.tagName === "P") {
            resultadoAnterior.remove();
        }

        form.insertAdjacentElement("afterend", parrafo);
    }
}

const formulario = new Formulario();