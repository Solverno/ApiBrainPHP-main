
from flask import Flask, Response, jsonify
from dotenv import load_dotenv
import os
from flask_mysqldb import MySQL
from flask_cors import CORS

app = Flask(__name__)
load_dotenv()
CORS(app) 
app.config['WTF_CSRF_ENABLED'] = False

# Configuración de la base de datos MySQL
app.config['MYSQL_HOST'] = os.getenv('MYSQL_HOST')
app.config['MYSQL_USER'] = os.getenv('MYSQL_USER')
app.config['MYSQL_PASSWORD'] = os.getenv('MYSQL_PASSWORD')
app.config['MYSQL_DB'] = os.getenv('MYSQL_DB')

mysql = MySQL(app)


@app.route('/')
def hello():
    diccionario = {
        'hola': 'hola mundo',
        'hola2': 'hola mundo2'
    }
    return jsonify(diccionario)


@app.route('/api/ver_pruebas_libro_clase/<id_periodo>/<id_asignatura>/<id_nivel>/<id_escuela>/<id_letracurso>', methods=['GET'])
def traer_pruebas(id_periodo, id_asignatura, id_nivel, id_escuela, id_letracurso):

    try:

        cur = mysql.connection.cursor()
        cur.execute(f"""select DISTINCT 
                        concat(t3.alu_firstname, ' ', t3.alu_lastname1, ' ', t3.alu_lastname2),
                        t4.alu_pie,
                        t4.alu_prio,
                        t1.idprueba,
                        t2.pru_name,
                        round(t1.nota, 1),
                        t1.porc_logro,
                        t1.simce,
                        (select 
                        pun_name 
                        from base_puntaje bp 
                        where t1.porc_logro BETWEEN pun_from and bp.pun_to) AS "Nivel de logro", 
                        (SELECT
                            CASE 
                                WHEN t1.simce BETWEEN 0 AND val_max_baj THEN val_nom_baj 
                                WHEN t1.simce BETWEEN val_min_med AND val_max_med THEN val_nom_med 
                                WHEN t1.simce BETWEEN val_min_alt AND 1000 THEN val_nom_alt 
                            END
                        FROM asignaturas_nivel_val anv 
                        WHERE idasignatura = {id_asignatura} AND idnivel = {id_nivel}) AS "Niveles de Aprendizaje"
                        from estadistica_resultado_alumno t1 
                        inner join prof_pruebas t2 on (t2.id = t1.idprueba)
                        inner join alumnos t3 on (t3.id = t1.idalumno)
                        inner join alumnos_pos t4 on (t4.alu_id  = t1.idalumno)
                        inner join prof_pruebas_cursos t5 on (t5.pru_id  = t1.idprueba and alu_per_id = {id_periodo})
                        INNER JOIN alumnos_prueba tx ON tx.alup_id = t1.idalumno AND tx.alup_pruebaid = t1.idprueba
                        where 
                        idalumno in (select alu_id from alumnos_pos ap where ap.alu_esc_id = {id_escuela} and alu_per_id = {id_periodo} and alu_nivel_id = {id_nivel} and alu_letra_curso_id = {id_letracurso})
                        and t2.pru_asi_id = {id_asignatura}
                        and t1.IdPeriodo = {id_periodo}
                        and t2.pru_nivel_id = {id_nivel}
                        group by t1.idprueba , t1.idalumno 
                        order by t3.alu_lastname1, t5.pos_limitfrom ;""")

        data_libro = cur.fetchall()
        cur.close()

        if not data_libro:
            return jsonify([]), 404

        resultados = []
        alumnos = {}

        for row in data_libro:

            nombre_alumno = row[0]
            prueba_id = row[3]
            nota = row[5]
            porcentaje = row[6]
            simce = row[7]
            nivel_logro = row[8]
            nivel_aprendizaje = row[9]

            alumno = alumnos.get(nombre_alumno)
            if not alumno:
                alumno = {
                    'nombre': nombre_alumno,
                    'Pie': row[1],
                    'Prio': row[2],
                    'Pruebas': {}
                }
                resultados.append(alumno)
                alumnos[nombre_alumno] = alumno

            alumno['Pruebas'][str(prueba_id)] = {
                'nota': nota,
                'porcentaje': porcentaje,
                'simce': simce,
                'nivel_logro': nivel_logro,
                'nivel_aprendizaje': nivel_aprendizaje
            }

        return jsonify(resultados)

    except Exception as e:
        print({'error': str(e)})
        return jsonify({'error': str(e)}), 500
    
@app.route('/api/ver_nombre_pruebas_libro_clase/<id_periodo>/<id_asignatura>/<id_nivel>/<id_escuela>/<id_letracurso>', methods=['GET'])
def traer_pruebas_nombre(id_periodo, id_asignatura, id_nivel, id_escuela, id_letracurso):
    try:
        # Verificar si el correo existe en la base de datos
        cur = mysql.connection.cursor()
        cur.execute(f"""select DISTINCT 
                        t1.idprueba,
                        t2.pru_name 
                        from estadistica_resultado_alumno t1 
                        inner join prof_pruebas t2 on (t2.id = t1.idprueba)
                        inner join alumnos t3 on (t3.id = t1.idalumno)
                        inner join alumnos_pos t4 on (t4.alu_id  = t1.idalumno)
                        inner join prof_pruebas_cursos t5 on (t5.pru_id  = t1.idprueba and alu_per_id = {id_periodo})
                        INNER JOIN alumnos_prueba tx ON tx.alup_id = t1.idalumno AND tx.alup_pruebaid = t1.idprueba
                        where 
                        idalumno in (select alu_id from alumnos_pos ap where ap.alu_esc_id = {id_escuela} and alu_per_id = {id_periodo} and alu_nivel_id = {id_nivel} and alu_letra_curso_id = {id_letracurso})
                        and t2.pru_asi_id = {id_asignatura}
                        and t1.IdPeriodo = {id_periodo}
                        and t2.pru_nivel_id = {id_nivel}
                        group by t1.idprueba , t1.idalumno 
                        order by t3.alu_lastname1, t5.pos_limitfrom ;""")
        data_libro = cur.fetchall()
        cur.close()

        if not data_libro:
            return jsonify([]), 404

        resultados_dict_list = [
            {
                'prueba_id': row[0],
                'nombre_prueba': row[1],
            }
            for row in data_libro
        ]

        return jsonify(resultados_dict_list)

    except Exception as e:
        print({'error': str(e)})
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8200, debug=False)