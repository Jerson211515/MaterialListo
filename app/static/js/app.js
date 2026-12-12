/*
 * app.js - Comportamiento del lado del cliente de MaterialListo.
 * Se mantiene en un archivo aparte (sin JavaScript "en línea")
 * para cumplir la política de seguridad de contenido (CSP).
 */
document.addEventListener("DOMContentLoaded", () => {
  // 1. Resumen dinámico del cuadernillo (páginas y peso de lo seleccionado)
  const selectores = document.querySelectorAll(".selector");
  const actualizar = () => {
    let cantidad = 0, paginas = 0, peso = 0;
    selectores.forEach((casilla) => {
      casilla.closest(".material").classList.toggle("elegido", casilla.checked);
      if (casilla.checked) {
        cantidad += 1;
        paginas += Number(casilla.dataset.paginas || 0);
        peso += Number(casilla.dataset.peso || 0);
      }
    });
    const texto = (id, valor) => { const el = document.getElementById(id); if (el) el.textContent = valor; };
    texto("r-cantidad", cantidad);
    texto("r-paginas", paginas);
    texto("r-peso", peso >= 1024 ? (peso / 1024).toFixed(1) + " MB" : peso + " KB");
  };
  selectores.forEach((casilla) => casilla.addEventListener("change", actualizar));
  actualizar();

  // 2. Confirmación antes de eliminar (formularios con data-confirmar)
  document.querySelectorAll("form[data-confirmar]").forEach((formulario) => {
    formulario.addEventListener("submit", (evento) => {
      if (!window.confirm(formulario.dataset.confirmar)) evento.preventDefault();
    });
  });
});
