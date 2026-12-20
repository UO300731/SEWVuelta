class Buscador {


    constructor() {

        const img = document.querySelector("search label img");
        if (img) {
            img.addEventListener("click", this.buscar.bind(this));
        }

        const input = document.querySelector("search input");
        if (input) {
            input.addEventListener("keypress", (event) => {
                if (event.key === "Enter") {
                    this.buscar();
                }
            });
        }
    }

    buscar(event) {
        this.limpiar_busqueda();
        const resultados = [];
        const input = document.querySelector("search input");

        if (!input) {
            return;
        }

        const valor = input.value;

        if (valor === "") {
            return;
        }

        const valorEscapado = valor.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');

        const regexp = new RegExp(valorEscapado, "gi");

        const tree = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
        let node = tree.nextNode();

        while (node) {
            regexp.lastIndex = 0;

            if (regexp.test(node.textContent)) {
                resultados.push(node);
            }

            node = tree.nextNode();
        }

        resultados.forEach(node => {

            const partes = node.textContent.split(
                new RegExp(`(${valorEscapado})`, "gi")
            );

            node.replaceWith(...partes.map((parte, indice) => {

                if (indice % 2 === 0) {
                    return document.createTextNode(parte);
                }

                const marca = document.createElement("mark");
                marca.textContent = parte;

                return marca;
            }));
        });
    }

    limpiar_busqueda() {
        const marks = document.querySelectorAll("mark");

        marks.forEach(mark => {
            const node = document.createTextNode(mark.textContent);
            mark.replaceWith(node);
        });

        document.body.normalize();
    }
}
const buscador = new Buscador();