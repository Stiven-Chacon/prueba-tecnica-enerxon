from app import line_progress

def test_rechazado_no_cuenta_como_terminado():
    rows = [{"Línea": "L1", "Estado": "END aprobado"}, {"Línea": "L1", "Estado": "END rechazado"}]
    assert line_progress(rows)["L1"] == 50.0
