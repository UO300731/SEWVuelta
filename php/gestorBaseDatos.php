<?php
/*
 * Clase GestorBaseDatos - Capa de Modelo y Persistencia (LaVuelta2026)
 * 
 * Gestiona la conexión con el servidor MySQL, la creación y mantenimiento de la
 * base de datos en Tercera Forma Normal (3FN), la importación de datos desde
 * ficheros heterogéneos (SQL, CSV, JSON y XML), la extracción web mediante scraping
 * y las consultas SQL necesarias para generar las clasificaciones oficiales de LaVuelta 2026.
 *
 * v1 - Jaime Solís Martínez 
 * v2 - B. Cristina Pelayo García-Bustelo
 */

declare(strict_types=1);
require_once 'scraper.php';

class GestorBaseDatos
{
    /* URL base que contiene las clasificaciones para usar en el scraper */
    private string $urlBaseEtapa = "https://www.lavuelta.es/es/clasificaciones/etapa-";
    private string $server;
    private string $username;
    private string $password;
    private string $database;

    /* TODO: Declaración de atributos de la clase */

    public function __construct(string $servidor, string $usuario, string $password, string $bdName)
    {
        $this->server = $servidor;
        $this->username = $usuario;
        $this->password = $password;
        $this->database = $bdName;
    }

    /* Establece una conexión con el servidor de bases de datos MySQL */
    private function conectarServidor(): mysqli
    {
        try {
            return new mysqli($this->server, $this->username, $this->password);
        } catch (mysqli_sql_exception $e) {
            throw new Exception("No se pudo conectar con el servidor de base de datos: " . $e->getMessage());
        }
    }

    /* Establece una conexión con la base de datos */
    private function conectarBaseDatos(): mysqli
    {
        try {
            $conexion = new mysqli($this->server, $this->username, $this->password, $this->database);
            $conexion->set_charset("utf8mb4"); /* Codificación de caracteres para nombres con tildes */
            return $conexion;
        } catch (mysqli_sql_exception $e) {
            throw new Exception("No se pudo conectar con la base de datos '{$this->database}': " . $e->getMessage());
        }
    }

    /* Lee y valida el contenido de un archivo .sql ubicado en la carpeta scripts-SQL */
    private function leerScriptSQL(string $nombreScript): string
    {
        $ruta = __DIR__ . "/scripts-SQL/" . $nombreScript;

        if (!file_exists($ruta)) {
            throw new Exception("No se encuentra el archivo '$ruta'.");
        }

        $contenido = file_get_contents($ruta);
        if ($contenido === false) {
            throw new Exception("No se pudo leer el contenido de '$ruta'.");
        }

        return $contenido;
    }

    /* TODO: Crea la base de datos y todas sus tablas ejecutando el script SQL inicial */
    /* Requiere control de excepciones y finally */
    public function crearBaseDatos(): string
    {
        $db = null;

        try {
            $db = $this->conectarServidor();

            if (!$db->multi_query($this->leerScriptSQL("crearBD-Lavuelta2026.sql"))) {
                throw new mysqli_sql_exception($db->error);
            }

            do {
                $resultado = $db->store_result();

                if ($resultado instanceof mysqli_result) {
                    $resultado->free();
                }

                if (!$db->more_results()) {
                    break;
                }

                if (!$db->next_result()) {
                    throw new mysqli_sql_exception($db->error);
                }

            } while (true);

            return "Base de datos creada con éxito";

        } catch (mysqli_sql_exception $e) {
            return "Error MySQL: " . htmlspecialchars($e->getMessage());

        } catch (Exception $e) {
            return "Error general: " . htmlspecialchars($e->getMessage());

        } finally {
            if ($db !== null) {
                $db->close();
            }
        }
    }

    /* TODO: Elimina por completo la base de datos (estructura y datos) ejecutando el script SQL de borrado */
    /* Requiere control de excepciones y finally */
    public function borrarBaseDatos(): string
    {
        $db = null;

        try {
            $db = $this->conectarServidor();

            $db->query($this->leerScriptSQL("borrarBD-Lavuelta2026.sql"));

            return "Base de datos eliminada correctamente";

        } catch (mysqli_sql_exception $e) {
            return "Error MySQL: " . htmlspecialchars($e->getMessage());

        } catch (Exception $e) {
            return "Error general: " . htmlspecialchars($e->getMessage());

        } finally {
            if ($db !== null) {
                $db->close();
            }
        }
    }

    /* TODO: Vacía el contenido de todas las tablas ejecutando el script SQL de reinicialización */
    /* Es necesario rereactivar las claves foráneas antes de finalizar el método */
    /* Requiere control de excepciones y finally */
    public function inicializarBaseDatos(): string
    {
        $db = null;

        try {
            $db = $this->conectarBaseDatos();

            if (!$db->multi_query($this->leerScriptSQL("reinicializarBD-Lavuelta2026.sql"))) {
                throw new mysqli_sql_exception($db->error);
            }

            do {
                $resultado = $db->store_result();

                if ($resultado instanceof mysqli_result) {
                    $resultado->free();
                }

                if (!$db->more_results()) {
                    break;
                }

                if (!$db->next_result()) {
                    throw new mysqli_sql_exception($db->error);
                }

            } while (true);

            return "Base de datos inicializada correctamente";

        } catch (mysqli_sql_exception $e) {
            return "Error MySQL: " . htmlspecialchars($e->getMessage());

        } catch (Exception $e) {
            return "Error general: " . htmlspecialchars($e->getMessage());

        } finally {
            if ($db !== null) {
                $db->close();
            }
        }
    }

    /* TODO: Carga la información de las 21 etapas de la carrera desde el archivo en formato CSV (etapas.csv) */
    /* Requiere control de excepciones y finally */
    public function cargarCSV(): string
    {
        $db = null;
        $csv = null;
        $stmt = null;

        try {
            $db = $this->conectarBaseDatos();

            $csv = fopen(__DIR__ . "/etapas.csv", "r");

            if ($csv === false) {
                throw new Exception("No se pudo abrir el CSV");
            }

            $stmt = $db->prepare(
                $this->leerScriptSQL("insertarEtapa.sql")
            );

            $etapa = 0;
            $fecha = "";
            $salida = "";
            $llegada = "";
            $km = 0.0;

            $stmt->bind_param("isssd", $etapa, $fecha, $salida, $llegada, $km);

            fgetcsv($csv, 0, ";");

            while (($campos = fgetcsv($csv, 0, ";")) !== false) {

                $etapa = (int) $campos[0];
                $fecha = $campos[1];
                $salida = $campos[2];
                $llegada = $campos[3];
                $km = (float) str_replace(" km", "", $campos[4]);

                $stmt->execute();
            }

            return "Etapas cargadas correctamente";

        } catch (mysqli_sql_exception $e) {
            return "Error MySQL: " . htmlspecialchars($e->getMessage());

        } catch (Exception $e) {
            return "Error general: " . htmlspecialchars($e->getMessage());

        } finally {
            if ($stmt !== null) {
                $stmt->close();
            }

            if ($csv !== null && $csv !== false) {
                fclose($csv);
            }

            if ($db !== null) {
                $db->close();
            }
        }
    }

    /* TODO: Carga los equipos y sus corredores desde el archivo en formato JSON (lavuelta.json) */
    /* Requiere control de excepciones y finally */
    public function cargarJSON(): string
    {
        $db = null;
        $stmtEquipo = null;
        $stmtCorredor = null;

        try {
            $db = $this->conectarBaseDatos();

            $datos = file_get_contents(__DIR__ . "/../js/lavuelta.json");

            if ($datos === false) {
                throw new Exception("No se pudo abrir el archivo JSON");
            }

            $json = json_decode($datos, true);

            if ($json === null) {
                throw new Exception("Error al leer el JSON: " . json_last_error_msg());
            }

            $stmtEquipo = $db->prepare(
                $this->leerScriptSQL("insertarEquipo.sql")
            );

            $stmtCorredor = $db->prepare(
                $this->leerScriptSQL("insertarCorredor.sql")
            );

            $idEquipo = 1;
            $codigoUCI = "";
            $nombreEquipo = "";

            $stmtEquipo->bind_param("iss", $idEquipo, $codigoUCI, $nombreEquipo);

            $dorsal = 0;
            $nombreCorredor = "";
            $nacionalidad = "";

            $stmtCorredor->bind_param("issi", $dorsal, $nombreCorredor, $nacionalidad, $idEquipo);

            foreach ($json["equipos"] as $equipo) {

                $codigoUCI = $equipo["codigo_uci"];
                $nombreEquipo = $equipo["nombre"];

                $stmtEquipo->execute();

                foreach ($equipo["corredores"] as $corredor) {

                    $dorsal = (int) $corredor["dorsal"];
                    $nombreCorredor = $corredor["nombre"] . " " . $corredor["apellidos"];
                    $nacionalidad = $corredor["nacionalidad_codigo"];

                    $stmtCorredor->execute();
                }

                $idEquipo++;
            }

            return "Equipos y corredores cargados correctamente";

        } catch (mysqli_sql_exception $e) {
            return "Error MySQL: " . htmlspecialchars($e->getMessage());

        } catch (Exception $e) {
            return "Error general: " . htmlspecialchars($e->getMessage());

        } finally {
            if ($stmtEquipo !== null) {
                $stmtEquipo->close();
            }

            if ($stmtCorredor !== null) {
                $stmtCorredor->close();
            }

            if ($db !== null) {
                $db->close();
            }
        }
    }

    /* TODO: Carga los abandonos de la carrera desde el archivo en formato XML (abandonos.xml) */
    /* Requiere control de excepciones y finally */
    public function cargarXML(): string
    {
        $db = null;
        $stmt = null;

        try {
            $db = $this->conectarBaseDatos();

            $xml = simplexml_load_file(__DIR__ . "/abandonos.xml");

            if ($xml === false) {
                throw new Exception("No se pudo leer el archivo XML");
            }

            $stmt = $db->prepare(
                $this->leerScriptSQL("insertarAbandono.sql")
            );

            $dorsal = 0;
            $etapa = 0;
            $motivo = "";

            $stmt->bind_param("iis", $dorsal, $etapa, $motivo);

            foreach ($xml->etapa as $etapaXML) {

                $etapa = (int) $etapaXML["numero"];

                foreach ($etapaXML->abandono as $abandono) {

                    $dorsal = (int) $abandono["dorsal"];
                    $motivo = (string) $abandono;

                    $stmt->execute();
                }
            }

            return "Abandonos cargados correctamente";

        } catch (mysqli_sql_exception $e) {
            if ((int) $e->getCode() === 1452) {
                return "No se pudieron cargar los abandonos porque hay corredores o etapas que no existen en la base de datos. 
                Recuerda que debes cargar primero las etapas y los corredores antes de cargar los abandonos.";

            } else {
                return "Error MySQL: " . htmlspecialchars($e->getMessage());
            }


        } catch (Exception $e) {
            return "Error general: " . htmlspecialchars($e->getMessage());

        } finally {
            if ($stmt !== null) {
                $stmt->close();
            }

            if ($db !== null) {
                $db->close();
            }
        }
    }

    /* TODO */
    /* Llama al scraper para obtener los corredores clasificados en una etapa concreta */
    /* Para la etapa 21 los datos se leen de etapa21.csv */
    /* Requiere control de excepciones y finally en la lectura del fichero csv */
    private function descargarDatosEtapa(int $numEtapa): array
    {
        if ($numEtapa === 21) {
            /* Lee la información de la etapa 21 desde el fichero etapa21.csv y la devuelve */
            $csv = null;
            $corredores = [];

            try {
                $csv = fopen(__DIR__ . "/etapa21.csv", "r");

                if ($csv === false) {
                    throw new Exception("No se pudo abrir el archivo etapa21.csv");
                }

                fgetcsv($csv, 0, ";");

                while (($campos = fgetcsv($csv, 0, ";")) !== false) {

                    $corredores[] = new Corredor(
                        $campos[0],
                        $campos[1],
                        $campos[2],
                        $campos[3],
                        $campos[4],
                        $campos[5],
                        $campos[6],
                        $campos[7]
                    );
                }

                return $corredores;

            } finally {
                if ($csv !== null && $csv !== false) {
                    fclose($csv);
                }
            }

        }

        /* Procesa la información de la etapa desde ScraperVuelta y la devuelve */
        $scraper = new ScraperVuelta($this->urlBaseEtapa . $numEtapa);

        return $scraper->procesar();
    }

    /* TODO: Vacía las clasificaciones previas y carga desde la etapa 1 hasta la etapa indicada utilizando el método descargarDatosEtapa */
    /* Se debe configurar el tiempo limite con set_time_limit para evitar el limite de tiempo de PHP para operaciones largas */
    /* Requiere control de excepciones y finally */
    public function obtenerClasificacionEtapas(int $etapa): string
    {
        $db = null;
        $stmt = null;

        try {
            set_time_limit(0);

            if ($etapa < 1 || $etapa > 21) {
                throw new Exception("El número de etapa debe estar entre 1 y 21");
            }

            $db = $this->conectarBaseDatos();

            $db->query($this->leerScriptSQL("vaciarClasificacionEtapa.sql"));

            $stmt = $db->prepare(
                $this->leerScriptSQL("insertarClasificacionEtapa.sql")
            );

            $numEtapa = 0;
            $dorsal = 0;
            $posicion = 0;
            $tiempo = 0;
            $bonificacion = 0;
            $penalizacion = 0;

            $stmt->bind_param(
                "iiiiii",
                $numEtapa,
                $dorsal,
                $posicion,
                $tiempo,
                $bonificacion,
                $penalizacion
            );

            for ($numEtapa = 1; $numEtapa <= $etapa; $numEtapa++) {

                $corredores = $this->descargarDatosEtapa($numEtapa);

                foreach ($corredores as $corredor) {

                    // Ignora los registros ficticios del scraper
                    if ((int) $corredor->dorsal === 0) {
                        continue;
                    }

                    $dorsal = (int) $corredor->dorsal;
                    $posicion = (int) $corredor->puesto;

                    $tiempo = $this->tiempoEnSegundos($corredor->tiempo);
                    $bonificacion = $this->tiempoEnSegundos($corredor->bonificacion);
                    $penalizacion = $this->tiempoEnSegundos($corredor->penalizacion);

                    $stmt->execute();
                }
            }

            return "Clasificaciones cargadas correctamente hasta la etapa $etapa";

        } catch (mysqli_sql_exception $e) {

            if ((int) $e->getCode() === 1452) {
                return "Error MySQL: No se pudieron cargar los abandonos porque hay corredores o etapas que no existen en la base de datos. "
                    . "Recuerda que debes cargar primero las etapas y los corredores antes de cargar los abandonos. "
                    . "Motivo técnico: " . htmlspecialchars($e->getMessage());
            }
            return "Error MySQL: " . htmlspecialchars($e->getMessage());

        } catch (Exception $e) {
            return "Error general: " . htmlspecialchars($e->getMessage());

        } finally {
            if ($stmt !== null) {
                $stmt->close();
            }

            if ($db !== null) {
                $db->close();
            }
        }
    }

    /* TODO: Método que abre una única conexión, detecta cual es la última etapa y devuelve todos los datos de las clasificaciones */
    /* Requiere control de excepciones y finally */
    public function obtenerDatosClasificaciones(): array
    {
        $db = null;
        $stmt = null;

        try {
            $db = $this->conectarBaseDatos();

            // Consulta la última etapa con clasificaciones
            $stmt = $db->prepare(
                $this->leerScriptSQL("consultarUltimaEtapa.sql")
            );

            $stmt->execute();

            $resultado = $stmt->get_result();

            $fila = $resultado->fetch_assoc();

            $stmt->close();
            $stmt = null;

            $etapaActual = (int) $fila["ultima"];

            if ($etapaActual === 0) {
                return [
                    "etapaActual" => 0,
                    "infoEtapa" => "",
                    "etapa" => [],
                    "general" => [],
                    "equipos" => []
                ];
            }

            return [
                "etapaActual" => $etapaActual,
                "infoEtapa" => $this->obtenerInfoEtapa($db, $etapaActual),
                "etapa" => $this->obtenerClasificacionEtapaIndividual($db, $etapaActual),
                "general" => $this->obtenerClasificacionGeneral($db, $etapaActual),
                "equipos" => $this->obtenerClasificacionEquipos($db, $etapaActual)
            ];

        } catch (mysqli_sql_exception $e) {
            throw new Exception("Error MySQL: " . $e->getMessage());

        } finally {
            if ($stmt !== null) {
                $stmt->close();
            }

            if ($db !== null) {
                $db->close();
            }
        }
    }

    /* TODO: Devuelve el texto ("Salida > Llegada - dd/mm/aaaa") de una etapa concreta */
    private function obtenerInfoEtapa(mysqli $conexion, int $etapa): string
    {
        $stmt = null;

        try {
            $stmt = $conexion->prepare(
                $this->leerScriptSQL("consultarInfoEtapa.sql")
            );

            $stmt->bind_param("i", $etapa);

            $stmt->execute();

            $resultado = $stmt->get_result();

            $fila = $resultado->fetch_assoc();

            if ($fila === null) {
                throw new Exception("No se encontró información de la etapa $etapa");
            }

            $fecha = date("d/m/Y", strtotime($fila["fecha"]));

            return $fila["salida"] . " > " . $fila["llegada"] . " – " . $fecha;

        } finally {
            if ($stmt !== null) {
                $stmt->close();
            }
        }
    }

    /* TODO: Clasificación individual de una etapa concreta */
    private function obtenerClasificacionEtapaIndividual(mysqli $conexion, int $etapa): array
    {
        $stmt = null;

        try {
            $stmt = $conexion->prepare(
                $this->leerScriptSQL("consultarClasificacionEtapa.sql")
            );

            $stmt->bind_param("i", $etapa);

            $stmt->execute();

            $resultado = $stmt->get_result();

            $clasificacion = [];

            while ($fila = $resultado->fetch_assoc()) {
                $clasificacion[] = [
                    "posicion" => $fila["posicion"],
                    "dorsal" => $fila["dorsal"],
                    "ciclista" => $fila["ciclista"],
                    "nacionalidad" => $fila["nacionalidad"],
                    "equipo" => $fila["equipo"],
                    "tiempo" => $fila["tiempo"]
                ];
            }

            return $clasificacion;

        } finally {
            if ($stmt !== null) {
                $stmt->close();
            }
        }
    }

    /* TODO: Clasificación general individual acumulada hasta $hastaEtapa */
    private function obtenerClasificacionGeneral(mysqli $conexion, int $hastaEtapa): array
    {
        $stmt = null;

        try {
            $stmt = $conexion->prepare(
                $this->leerScriptSQL("consultarClasificacionGeneral.sql")
            );

            $stmt->bind_param("ii", $hastaEtapa, $hastaEtapa);

            $stmt->execute();

            $resultado = $stmt->get_result();

            $clasificacion = [];
            $posicion = 1;

            while ($fila = $resultado->fetch_assoc()) {
                $clasificacion[] = [
                    "posicion" => $posicion,
                    "dorsal" => $fila["dorsal"],
                    "ciclista" => $fila["ciclista"],
                    "nacionalidad" => $fila["nacionalidad"],
                    "equipo" => $fila["equipo"],
                    "tiempo" => $fila["tiempo_total"]
                ];

                $posicion++;
            }

            return $clasificacion;

        } finally {
            if ($stmt !== null) {
                $stmt->close();
            }
        }
    }

    /* TODO: Clasificación general por equipos hasta $hastaEtapa (suma de los 3 mejores tiempos por etapa) */
    private function obtenerClasificacionEquipos(mysqli $conexion, int $hastaEtapa): array
    {
        $stmt = null;

        try {
            $stmt = $conexion->prepare(
                $this->leerScriptSQL("consultarClasificacionEquipos.sql")
            );

            $stmt->bind_param("i", $hastaEtapa);

            $stmt->execute();

            $resultado = $stmt->get_result();

            $tiemposEquipos = [];

            while ($fila = $resultado->fetch_assoc()) {

                $clave = $fila["etapa"] . "-" . $fila["id_equipo"];

                if (!isset($tiemposEquipos[$clave])) {
                    $tiemposEquipos[$clave] = [
                        "id_equipo" => $fila["id_equipo"],
                        "codigo_uci" => $fila["codigo_uci"],
                        "equipo" => $fila["equipo"],
                        "tiempo" => 0,
                        "corredores" => 0
                    ];
                }

                // Solo suma los tres mejores tiempos de cada equipo y etapa
                if ($tiemposEquipos[$clave]["corredores"] < 3) {

                    $tiemposEquipos[$clave]["tiempo"] += (int) $fila["tiempo_segundos"];

                    $tiemposEquipos[$clave]["corredores"]++;
                }
            }

            // Suma los tiempos de todas las etapas para cada equipo
            $clasificacionEquipos = [];

            foreach ($tiemposEquipos as $datos) {

                $idEquipo = $datos["id_equipo"];

                if (!isset($clasificacionEquipos[$idEquipo])) {
                    $clasificacionEquipos[$idEquipo] = [
                        "codigo_uci" => $datos["codigo_uci"],
                        "equipo" => $datos["equipo"],
                        "tiempo" => 0
                    ];
                }

                $clasificacionEquipos[$idEquipo]["tiempo"] += $datos["tiempo"];
            }

            // Ordena los equipos por tiempo total, de menor a mayor
            usort($clasificacionEquipos, function ($a, $b) {
                return $a["tiempo"] <=> $b["tiempo"];
            });

            // Prepara el array final con las posiciones y los tiempos formateados
            $resultadoFinal = [];
            $posicion = 1;

            foreach ($clasificacionEquipos as $equipo) {

                $segundos = $equipo["tiempo"];

                $horas = intdiv($segundos, 3600);
                $minutos = intdiv($segundos % 3600, 60);
                $segundosRestantes = $segundos % 60;

                $resultadoFinal[] = [
                    "posicion" => $posicion,
                    "codigo_uci" => $equipo["codigo_uci"],
                    "equipo" => $equipo["equipo"],
                    "tiempo" => sprintf("%02d:%02d:%02d", $horas, $minutos, $segundosRestantes)
                ];

                $posicion++;
            }

            return $resultadoFinal;

        } finally {
            if ($stmt !== null) {
                $stmt->close();
            }
        }
    }


    /* Convierte cadenas de tiempo ("04h 58' 01''", "B : 10''") a segundos enteros */
    private function tiempoEnSegundos(string $tiempo): int
    {
        $limpio = trim(str_replace(['B :', 'P :', '+', 'h', "''", "'"], ' ', $tiempo));

        if ($limpio === '' || $limpio === '-') {
            return 0;
        }

        $partes = array_map('intval', preg_split('/\s+/', $limpio));

        if (count($partes) === 3) {
            return ($partes[0] * 3600) + ($partes[1] * 60) + $partes[2];
        }
        if (count($partes) === 2) {
            return ($partes[0] * 60) + $partes[1];
        }

        return $partes[0] ?? 0;
    }

} // Fin de la clase GestorBaseDatos
