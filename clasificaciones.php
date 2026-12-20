<?php 
            
declare(strict_types=1);

require_once 'php/controladorClasificaciones.php';

$controlador = new ControladorClasificaciones();
$contenidoMain = $controlador->obtenerContenidoMain();
?>
<!DOCTYPE HTML>

<html lang="es">

<head>
    <!-- Datos que describen el documento -->
    <meta charset="UTF-8" />
    <title>LaVuelta2026: Clasificaciones</title>
    <link rel="icon" type="image/png" href="multimedia/favicon.ico" />
    <meta name="author" content="Olai Navarro Baizán" />
    <meta name="description" content="Documento clasificaciones del proyecto LaVuelta2026" />

    <meta name="viewport" content="width=device-width, initial-scale=1.0" />

    <!--Enlace a las hojas de estilo-->
    <link rel="stylesheet" type="text/css" href="estilo/estilo.css" />
    <link rel="stylesheet" type="text/css" href="estilo/layout.css" />

    <script src="js/menu.js" defer></script>
    <script src="js/buscador.js" defer></script>
</head>

<body>
    <!-- contenido de clasificaciones.php  -->
    <header>
        <h1><a href="./index.html" title="Página principal de LaVuelta2026">LaVuelta2026</a></h1>
        <button type="button" aria-label="Abrir menú de navegación" aria-expanded="false">☰</button>
        <nav>
            <a href="./index.html" title="Documento index del proyecto">Inicio</a>
            <a href="./ciclista.html" title="Documento ciclista del proyecto">Ciclista</a>
            <a href="./equipo.html" title="Documento equipo del proyecto">Equipo</a>
            <a href="./etapa.html" title="Documento etapa del proyecto">Etapa</a>
            <a href="./meteorologia.html" title="Documento meteorologia del proyecto">Meteorologia</a>
            <a href="./clasificaciones.php" title="Documento clasificaciones del proyecto" aria-current="page">Clasificaciones</a>
            <a href="./juegos.html" title="Documento juegos del proyecto">Juegos</a>
            <a href="./ayuda.html" title="Documento ayuda del proyecto">Ayuda</a>
        </nav>
    </header>

    <!--Herramientas-->
    <div>
        <search aria-label="Buscador">
            <label for="busqueda">
                <img alt="icono lupa" src="multimedia/buscador.png" />
            </label>
            <input type="search" id="busqueda" aria-label="Buscar" placeholder="Buscar…" />
        </search>
        <a href="php/admin.php" title="Acceso al apartado administrador">
            <img src="multimedia/admin.png" alt="icono admin" width="16" height="16" />
            Admin
        </a>
    </div>


    <nav aria-label="migas">
        <ol>
            <li><a href="./index.html">Inicio</a></li>
            <li>>></li>
            <li>Clasificaciones</li>
        </ol>
    </nav>
    <main>
         <?= $contenidoMain ?>
    </main>

    <footer>
        <p>Olai Navarro Baizan</p>
        <address>
            Contacto:
            <a href="mailto:UO300731@uniovi.es">UO300731@uniovi.es</a>
        </address>
    </footer>
</body>

</html>