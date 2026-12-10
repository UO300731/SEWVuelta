
class Noticias{

    #busqueda
    #url


    constructor(busqueda,url){
        this.#busqueda=busqueda;
        this.#url=url;
    }

    buscar() {
    
        return fetch(this.#url+"&search="+encodeURIComponent(this.#busqueda)).then(respuesta => {
            if (!respuesta.ok) {
                throw new Error('Error al obtener las noticias');
            }
            return respuesta.json();
            }).then(datos => {
            return datos;
        }).catch(error => {
            console.error('Error:', error);
        });
    }

    procesarInformacion(datos) {

        const noticias = datos.data;
        const noticiasProcesadas = [];

        noticias.forEach(noticia => {

            const noticiaProcesada = {
                titular: noticia.title,
                entradilla: noticia.description,
                enlace: noticia.url
            };
           

            noticiasProcesadas.push(noticiaProcesada);

        });

        return noticiasProcesadas;

    }

   mostrarNoticias(noticias) {

    
    noticias.forEach(noticia => {

        const article = document.createElement("article");

        const h3 = document.createElement("h3");
        h3.textContent = noticia.titular;

        const p = document.createElement("p");
        p.textContent = noticia.entradilla;

        const enlace = document.createElement("a");
        enlace.href = noticia.enlace;
        enlace.textContent = "Leer noticia";

        article.appendChild(h3);
        article.appendChild(p);
        article.appendChild(enlace);

        $("main section").append(article);

    });

    

    }
}
url = "https://api.thenewsapi.com/v1/news/all?api_token=ayaUHELiElZxzDBNx5tddcfqasMo74aqUykHElks&language=es";
const noticias = new Noticias("Vuelta Ciclista a España 2026 Groupama-FDJ", url);

noticias.buscar().then(datos => {
    if (datos) {
        const noticiasProcesadas = noticias.procesarInformacion(datos);
        noticias.mostrarNoticias(noticiasProcesadas);
    }
});