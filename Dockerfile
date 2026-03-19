# importando la libreria base para el proyecto, pueden ser varias librerias
FROM python:3

# crea la ruta de donde estara toda la data
WORKDIR /app

# Instala virtualenv para docker
RUN pip install virtualenv

# Crea un entorno virtual, para uso de la api
RUN virtualenv env

# Activa el entorno virtual usando source
RUN /bin/bash -c "source env/bin/activate"

# Copia el archivo requirements.txt al contenedor (el punto es la ruta en la que esta el dockerfile)
COPY requirements.txt .

# Instala las dependencias dentro del entorno virtual
RUN env/bin/pip install --no-cache-dir -r requirements.txt

# copiar todos los archivos de mi proyecto 
COPY . .

# Crea un archivo .env con las variables de entorno
RUN echo "MYSQL_DB='aulaeduc_sistema'" >> .env && \
    echo "MYSQL_USER='aulaeduc_system'" >> .env && \
    echo "MYSQL_PASSWORD='£0f915Bz1uHI:R:'" >> .env && \
    echo "MYSQL_HOST='34.176.48.144'" >> .env && \
    echo "DB_PORT='3306'" >> .env

# ejecutar todo esto con un comando en cmd
CMD [ "env/bin/python", "app.py"]
