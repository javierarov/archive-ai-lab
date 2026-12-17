"""Pruebas de los verificadores propios del Gate 3; nunca requieren Docker ni red."""
import copy

import ensayo_demo as demo
import medir_guion
import rubrica_gate3 as rubrica
import verificar_gate3 as gate


def test_rubrica_suma_cien_y_criterios_son_distintos():
    assert len(rubrica.CRITERIOS)==8
    assert sum(c['peso'] for c in rubrica.CRITERIOS)==100
    assert len({c['id'] for c in rubrica.CRITERIOS})==8


def test_no_compensable_de_defensa_requiere_persona():
    e={k:(1.0,'PASA') for k in gate.FUENTES}
    estados={c['id']:estado for c,estado in gate.no_compensables(e)}
    assert estados['NC-3']=='EVALUADOR'
    assert estados['NC-4']=='PASA (parcial)'


def test_gestor_no_inventa_fuentes_que_no_ejecuto():
    valor,razon=gate.ejecutar_fuente('demo',con_docker=False)
    assert valor is None
    assert '--con-docker' in razon
    valor,razon=gate.ejecutar_fuente('frio',completo=False)
    assert valor is None
    assert '--completo' in razon


def test_analiza_cobertura_parcial_aunque_script_devuelva_error():
    factor,info=gate.leer_resultado('6 de 7 comprobaciones cumplidas',1)
    assert factor==6/7
    assert info=='6/7'


def test_rango_puntaje_desconocido_no_se_afirma_como_aprobado():
    datos={'ficha':(1.0,'existe'),'transferencia':(0.0,'pendiente')}
    _,bajo,alto=gate.evaluar_criterios(datos)
    assert bajo<alto<100


def test_contrato_demo_valida_respuesta_con_fuente():
    paso=demo.PASOS[3]
    texto='{"estado":"completado","respuesta":"Metadatos [1]","fuentes":[{"id":"RAG-001"}]}'
    datos={'estado':'completado','respuesta':'Metadatos [1]','fuentes':[{'id':'RAG-001'}]}
    assert demo.evaluar(paso,200,texto,datos)==[]


def test_contrato_demo_detecta_fuentes_falsas():
    paso=demo.PASOS[3]
    texto='{"estado":"completado","respuesta":"sin fuentes","fuentes":[]}'
    datos={'estado':'completado','respuesta':'sin fuentes','fuentes':[]}
    assert demo.evaluar(paso,200,texto,datos)


def test_reloj_incluye_interacciones_humanas():
    resultados=[(True,0.01,{'id':p['id']}) for p in demo.PASOS]
    ok,segundos,habla,teclado,red=demo.tiempo_estimado(resultados)
    assert teclado==8*len(demo.PASOS)
    assert segundos>teclado
    assert ok


def test_respaldo_determinista_y_con_modo_demo():
    resultados=[(True,0.01,{'id':p['id'],'correcto':True}) for p in demo.PASOS]
    texto1=demo.crear_respaldo(resultados)
    texto2=demo.crear_respaldo(copy.deepcopy(resultados))
    assert texto1==texto2
    assert 'simulados' in texto1
    assert 'Huella' in texto1


def test_el_guion_declara_cada_paso_del_ensayo():
    texto=medir_guion.GUION.read_text(encoding='utf-8')
    filas=medir_guion.comprobar(texto)
    assert len(filas)==9
    assert all(ok for _,_,ok,_ in filas), filas
