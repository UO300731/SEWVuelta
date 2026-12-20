
class Carrusel {

    #busqueda;
    #actual;
    #maximo;
    #fotografias;

    constructor() {
        this.#busqueda = "vuelta ciclista";
        this.#actual = 0;
        this.#maximo = 4;
        this.#fotografias = [];
    }

    getFotografias() {
        var flickrAPI = "https://api.flickr.com/services/feeds/photos_public.gne?jsoncallback=?";
        $.getJSON(flickrAPI,
            {
                tags: this.#busqueda,
                tagmode: "any",
                format: "json"
            })
            .done((data) => {
                this.#fotografias = data.items.slice(0, 5);

                this.procesarJSONFotografias();
                this.mostrarFotografias();
            });
    }

    procesarJSONFotografias() {


        var fotografias = [];

        this.#fotografias.forEach(foto => {

            fotografias.push({
                src: foto.media.m.replace("_m.jpg", "_z.jpg"),
                alt: foto.title
            });

        });

        this.#fotografias = fotografias;


    }

    mostrarFotografias() {

        var article = $("<article>");

        var h2 = $("<h2>");
        h2.text("Instantáneas de LaVuelta");

        article.append(h2);

        var imagen = $("<img>");

        imagen.attr("src", this.#fotografias[this.#actual].src);
        imagen.attr("alt", this.#fotografias[this.#actual].alt);

        article.append(imagen);

        article.insertAfter("main h2");

        setInterval(() => {
            this.cambiarFotografia();
        }, 3000);

    }

    cambiarFotografia() {

        this.#actual++;

        if (this.#actual > this.#maximo) {
            this.#actual = 0;
        }

        $("article img").attr("src", this.#fotografias[this.#actual].src);
        $("article img").attr("alt", this.#fotografias[this.#actual].alt);

    }
}
const carrusel = new Carrusel();
carrusel.getFotografias();
