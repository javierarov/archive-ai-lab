"""El registro externo requiere hechos, no placeholders."""
import pytest
import transferencia as t
import registrar_transferencia as r


def test_rechaza_sesion_sin_tercera_persona(monkeypatch):
    monkeypatch.setattr(t,'PRUEBA_REALIZADA',False)
    with pytest.raises(ValueError,match='pendiente'):
        r.contenido()


def test_acepta_datos_estructurados_solo_si_se_declaran_reales(monkeypatch):
    monkeypatch.setattr(t,'PRUEBA_REALIZADA',True)
    monkeypatch.setattr(t,'PERSONA','Participante de prueba')
    monkeypatch.setattr(t,'FECHA','2026-12-17')
    monkeypatch.setattr(t,'PASADAS',[dict(id='P-01',minutos=10,preguntas=0,primera_respuesta=True,nota='Ejemplo exclusivo de test unitario')])
    monkeypatch.setattr(t,'OBSERVACIONES',[])
    assert 'Huella de la sesión' in r.contenido()
