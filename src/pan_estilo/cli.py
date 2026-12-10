"""Línea de comandos: `uv run pan-estilo <comando>`."""

import argparse
from pathlib import Path

from .config import DIR_SALIDAS, NIVELES, Parametros


def _argumentos() -> argparse.Namespace:
    p = Parametros()
    parser = argparse.ArgumentParser(prog="pan-estilo", description=__doc__)
    sub = parser.add_subparsers(dest="comando", required=True)
    sub.add_parser("descargar", help="Descarga y verifica el dataset")

    ev = sub.add_parser("evaluar", help="Ejecuta el experimento y genera los outputs")
    ev.add_argument("--niveles", nargs="+", choices=NIVELES, default=list(NIVELES))
    ev.add_argument("--docs-entrenamiento", type=int, default=p.docs_entrenamiento)
    ev.add_argument("--docs-ajuste", type=int, default=p.docs_ajuste)
    ev.add_argument("--docs-validacion", type=int, default=p.docs_validacion, help="0 = todos")
    ev.add_argument("--bootstrap", type=int, default=p.replicas_bootstrap)
    ev.add_argument("--procesos", type=int, default=p.procesos)
    ev.add_argument("--semilla", type=int, default=p.semilla)
    ev.add_argument("--salida", type=Path, default=DIR_SALIDAS)

    pro = sub.add_parser("propuesta", help="Evalúa la propuesta de 06_pan26_propuesta_ventanas.md")
    pro.add_argument("--niveles", nargs="+", choices=NIVELES, default=list(NIVELES))
    pro.add_argument("--docs-ajuste", type=int, default=p.docs_ajuste)
    pro.add_argument("--docs-validacion", type=int, default=p.docs_validacion, help="0 = todos")
    pro.add_argument("--bootstrap", type=int, default=p.replicas_bootstrap)
    pro.add_argument("--salida", type=Path, default=DIR_SALIDAS / "propuesta")

    v2 = sub.add_parser(
        "propuesta-v2", help="Evalúa la propuesta de 07_pan26_propuesta_orden_palabras.md"
    )
    v2.add_argument("--niveles", nargs="+", choices=NIVELES, default=list(NIVELES))
    v2.add_argument("--prueba", type=int, default=0, help="N documentos; no toca la reserva")
    v2.add_argument("--salida", type=Path, default=DIR_SALIDAS / "propuesta_v2")

    su = sub.add_parser("supervisado", help="Experimento de 08_pan26_supervisado.md")
    su.add_argument("--niveles", nargs="+", choices=NIVELES, default=list(NIVELES))
    su.add_argument(
        "--prueba", type=int, default=0, help="N documentos; no toca la partición final"
    )
    su.add_argument("--verificar", default="", help="run_id a reproducir")

    pan = sub.add_parser("pan11", help="Experimento de 05_pan_pc11_evaluacion.md")
    pan.add_argument("--prueba", type=int, default=0, help="N documentos; solo comprueba ejecución")
    pan.add_argument("--verificar", default="", help="run_id a reproducir")

    p10 = sub.add_parser("pan10", help="Desarrollo en PAN-PC-10 (04_pan_pc10_desarrollo.md)")
    p10.add_argument("--prueba", type=int, default=0, help="N documentos; solo comprueba ejecución")

    fin = sub.add_parser(
        "pan10-final", help="Evaluación única en PAN-PC-11 (04_pan_pc10_desarrollo.md)"
    )
    fin.add_argument("--desde", required=True, help="run_id del desarrollo en PAN-PC-10")
    fin.add_argument("--prueba", type=int, default=0)
    fin.add_argument("--verificar", default="", help="run_id a reproducir")

    sub.add_parser("pan11-complemento", help="Corrección por oración y diagnóstico")

    sub.add_parser(
        "es-construir", help="Construye el conjunto en español (02_corpus_tesis_espanol.md)"
    )

    es = sub.add_parser(
        "es-evaluar", help="Evaluación única en español (02_corpus_tesis_espanol.md)"
    )
    es.add_argument("--prueba", type=int, default=0, help="N documentos de adaptación")
    es.add_argument("--verificar", default="", help="run_id a reproducir")

    c2 = sub.add_parser("es-construir-v2", help="Documentos de 03_metodo_evaluado_y_enmiendas.md")
    c2.add_argument("conjunto", choices=("desarrollo", "desarrollo_s43", "prueba_nueva"))

    d2 = sub.add_parser("es-desarrollar", help="Desarrollo de la propuesta en español")
    d2.add_argument("--prueba", type=int, default=0)

    sub.add_parser(
        "es-mejorar", help="Mejoras de la enmienda 1 de 03_metodo_evaluado_y_enmiendas.md"
    )

    be = sub.add_parser("es-beto-vectores", help="Representaciones de BETO por bloque")
    be.add_argument("--conjunto", default="desarrollo")
    be.add_argument("--variante", default="mismo_tema")
    be.add_argument("--prueba", type=int, default=0, help="N documentos; solo mide el tiempo")
    sub.add_parser("es-beto", help="Evalúa BETO en desarrollo (enmienda 4)")

    f2 = sub.add_parser("es-propuesta-final", help="Evaluación única en tesis nuevas")
    f2.add_argument("--desde", required=True)
    f2.add_argument("--prueba", type=int, default=0, help="N documentos de desarrollo")
    f2.add_argument("--verificar", default="")

    an = sub.add_parser("es-analizar", help="Marca fragmentos sospechosos de un PDF")
    an.add_argument("pdf", type=Path)
    an.add_argument("--desde", required=True, help="run_id de es-desarrollar")

    sub.add_parser("comparar", help="Genera 09_comparacion_resultados.md desde el registro")

    re = sub.add_parser("registro", help="Muestra o completa experimentos/registro.csv")
    re.add_argument("--importar", action="store_true", help="Añade las corridas previas")
    re.add_argument("--dataset", default="")

    pr = sub.add_parser("predecir", help="Interfaz oficial: directorio de entrada -> soluciones")
    pr.add_argument("-i", "--entrada", type=Path, required=True)
    pr.add_argument("-o", "--salida", type=Path, required=True)
    pr.add_argument("--modelo", type=Path, required=True, help="outputs/modelos/<nivel>.joblib")
    pr.add_argument("--metodo", default="supervisado_combinado")
    pr.add_argument("--regla", choices=("global", "documento"), default="global")
    return parser.parse_args()


def main() -> None:
    a = _argumentos()
    # Importaciones diferidas: `--help` responde sin cargar spaCy ni scikit-learn
    if a.comando == "descargar":
        from .descargar import descargar_dataset

        descargar_dataset()
    elif a.comando == "evaluar":
        from .descargar import descargar_dataset
        from .pipeline import ejecutar_nivel
        from .reportes import generar_reportes

        if a.docs_entrenamiento < 1 or a.docs_ajuste < 1:
            raise SystemExit("--docs-entrenamiento y --docs-ajuste deben ser mayores que 0")
        descargar_dataset()
        p = Parametros(
            semilla=a.semilla,
            docs_entrenamiento=a.docs_entrenamiento,
            docs_ajuste=a.docs_ajuste,
            docs_validacion=a.docs_validacion,
            replicas_bootstrap=a.bootstrap,
            procesos=a.procesos,
        )
        tiempos: list = []
        resultados = [ejecutar_nivel(n, p, tiempos) for n in a.niveles]
        generar_reportes(resultados, p, tiempos, a.salida)
        print(f"\nListo. Revisa {a.salida / 'reporte.md'}")
    elif a.comando == "propuesta":
        from .descargar import descargar_dataset
        from .experimento_propuesta import ejecutar_propuesta

        descargar_dataset()
        p = Parametros(
            docs_ajuste=a.docs_ajuste,
            docs_validacion=a.docs_validacion,
            replicas_bootstrap=a.bootstrap,
        )
        ejecutar_propuesta(a.niveles, p, a.salida)
        print(f"\nListo. Revisa {a.salida / 'reporte.md'}")
    elif a.comando == "propuesta-v2":
        from .descargar import descargar_dataset
        from .experimento_v2 import ejecutar_v2

        if a.prueba and a.salida == DIR_SALIDAS / "propuesta_v2":
            raise SystemExit("Con --prueba indica otra --salida")
        descargar_dataset()
        ejecutar_v2(a.niveles, Parametros(), a.salida, a.prueba)
        print(f"\nListo. Revisa {a.salida / 'reporte.md'}")
    elif a.comando == "supervisado":
        from .experimento_supervisado import ejecutar_supervisado

        destino = ejecutar_supervisado(a.niveles, Parametros(), a.prueba, a.verificar)
        print(f"\nListo. Revisa {destino / 'reporte.md'}")
    elif a.comando == "pan11":
        from .pan11_experimento import ejecutar_pan11

        destino = ejecutar_pan11(Parametros(), a.prueba, a.verificar)
        print(f"\nListo. Revisa {destino / 'reporte.md'}")
    elif a.comando == "pan10":
        from .pan10_experimento import desarrollar

        destino = desarrollar(Parametros(), a.prueba)
        print(f"\nListo. Revisa {destino / 'reporte.md'}")
    elif a.comando == "pan10-final":
        from .pan10_experimento import evaluar_final

        destino = evaluar_final(Parametros(), a.desde, a.prueba, a.verificar)
        print(f"\nListo. Revisa {destino / 'reporte.md'}")
    elif a.comando == "pan11-complemento":
        from .pan11_complemento import ejecutar_complemento

        print(f"Listo. Revisa {ejecutar_complemento(Parametros()) / 'reporte.md'}")
    elif a.comando == "es-construir":
        import json

        from .es_construccion import construir_corpus

        print(json.dumps(construir_corpus(), indent=2, ensure_ascii=False))
    elif a.comando == "es-evaluar":
        from .es_experimento import evaluar_es

        destino = evaluar_es(Parametros(), a.prueba, a.verificar)
        print(f"\nListo. Revisa {destino / 'reporte.md'}")
    elif a.comando == "es-construir-v2":
        import json

        from .es_propuesta import construir_v2

        print(json.dumps(construir_v2(a.conjunto), indent=2, ensure_ascii=False))
    elif a.comando == "es-desarrollar":
        from .es_propuesta import desarrollar

        destino = desarrollar(Parametros(), a.prueba)
        print(f"\nListo. Revisa {destino / 'reporte.md'}")
    elif a.comando == "es-mejorar":
        from .es_propuesta import mejorar

        print(f"\nListo. Revisa {mejorar(Parametros()) / 'reporte.md'}")
    elif a.comando == "es-beto-vectores":
        from .es_beto import incrustar_conjunto

        incrustar_conjunto(a.conjunto, a.variante, a.prueba)
    elif a.comando == "es-beto":
        from .es_beto import mejorar_beto

        print(f"\nListo. Revisa {mejorar_beto(Parametros()) / 'reporte.md'}")
    elif a.comando == "es-propuesta-final":
        from .es_propuesta import evaluar_final

        destino = evaluar_final(Parametros(), a.desde, a.prueba, a.verificar)
        print(f"\nListo. Revisa {destino / 'reporte.md'}")
    elif a.comando == "es-analizar":
        from .es_propuesta import analizar_pdf

        print(f"Listo. Revisa {analizar_pdf(a.pdf, a.desde)}")
    elif a.comando == "comparar":
        from .comparar import comparar

        print(f"Listo. Revisa {comparar()}")
    elif a.comando == "registro":
        from .registro import importar_anteriores, leer_registro

        if a.importar:
            print(f"{importar_anteriores(DIR_SALIDAS)} filas importadas")
        t = leer_registro()
        if a.dataset:
            t = t[t.dataset == a.dataset]
        columnas = ["run_id", "paradigma", "particion", "nivel", "metodo", "valor"]
        print(t[columnas].to_string(index=False))
    else:
        from .prediccion import predecir

        n = predecir(a.entrada, a.salida, a.modelo, a.metodo, a.regla)
        print(f"{n} soluciones escritas en {a.salida}")


if __name__ == "__main__":
    main()
