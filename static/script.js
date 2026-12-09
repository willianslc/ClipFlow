async function colarLink() {
  try {
    const texto = await navigator.clipboard.readText();
    document.getElementById("linkInput").value = texto;
  } catch (e) {
    alert("Permita o acesso à área de transferência ou cole com Ctrl+V.");
  }
}

function limparCampo() {
  const input = document.getElementById("linkInput");
  input.value = "";
  document.getElementById("resultado").innerHTML = "";
  input.focus();
}

async function verificarLink() {
  const link = document.getElementById("linkInput").value.trim();
  const resultado = document.getElementById("resultado");
  const btn = document.getElementById("btnBuscar");

  if (!link) {
    resultado.innerHTML = "<p class='erro'>Por favor, cole um link primeiro.</p>";
    return;
  }

  btn.disabled = true;
  btn.textContent = "Consultando...";
  resultado.innerHTML = "<p class='aviso-escolha'>Verificando resoluções disponíveis...</p>";

  try {
    const resposta = await fetch("/api/buscar", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ url: link })
    });

    const dados = await resposta.json();

    if (!resposta.ok) {
      resultado.innerHTML = `<p class='erro'>${dados.erro}</p>`;
      return;
    }

    const botoes = dados.opcoes.map(op => `
      <a class="btn-opcao" href="/api/baixar?url=${encodeURIComponent(link)}&res=${op.id}">
        <strong>${op.titulo}</strong>
        <span>${op.subtitulo}</span>
      </a>
    `).join("");

    resultado.innerHTML = `
      <p id="tituloVideo"></p>
      <p class="aviso-escolha">Escolha a resolução (o download começa na hora):</p>
      <div class="opcoes-grid">${botoes}</div>
    `;
    document.getElementById("tituloVideo").textContent = `${dados.plataforma} — ${dados.titulo}`;
  } catch (e) {
    resultado.innerHTML = "<p class='erro'>Erro ao conectar com o servidor.</p>";
  } finally {
    btn.disabled = false;
    btn.textContent = "Baixar";
  }
}
