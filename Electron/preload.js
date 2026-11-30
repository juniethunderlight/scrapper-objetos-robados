
function readFromPy(){                                        //RESCATA EL NOMBRE DE APP.PY

  //LEE EL INPUT DEL HTML
  var nombre_producto = document.querySelector("input[name='productoBuscado']").value 
  if(nombre_producto == "") nombre_producto = "flexo pez"
  var codigo_postal = document.querySelector("input[name='codigoPostal']").value
  var latitud = document.querySelector("input[name='latitud']").value
  var longitud = document.querySelector("input[name='longitud']").value

  console.log("Ejecutando...")
  //console.log(codigo_postal)
  //console.log(latitud)
  //console.log(longitud)

  //PROCESO HIJO
  const spawn = require("child_process").spawn                //genera procesos con los que podemos interactuar
  const pythonProcess = spawn("python", ["app.py", "main", nombre_producto, codigo_postal, latitud, longitud])

  let pythonResponse = ""                                     //inicializamos una variable para almacenar la respuesta del script de python
  pythonProcess.stdout.on("data", function(data){             //para recibir datos enviados por el subproceso
    pythonResponse += data.toString()                         //convertiremos los datos recibidos en cadenas de texto.
  })
  pythonProcess.stdout.on("end", function(){
    const dic = pythonResponse                              //fin: cuando ya no quedan más datos
    console.log(dic)                                       //IMPRIMIR POR PANTALLA EL RESULTADO RESCATADO DE APP.PY
  })
  pythonProcess.stdin.end()
}

function botonExecute(){
  const btnEx = document.querySelector(".execute");        //ENCONTRAR ELEMENTO
  btnEx.addEventListener("click", function () {            //PULSAR BOTÓN
    readFromPy()
  });
}

function versiones(){
  const replaceText = (selector, text) => {
    const element = document.getElementById(selector)
    if (element) element.innerText = text
  }
  for (const dependency of ['chrome', 'node', 'electron']) {
    replaceText(`${dependency}-version`, process.versions[dependency])
  }
}

window.addEventListener('DOMContentLoaded', () => {

  //VERSIONES
  versiones()

  //BOTONES
  botonExecute()

})
