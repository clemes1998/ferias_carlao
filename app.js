import {
  estadoEm, restanteMs, partes, progresso, linkWhatsApp, lerAgora,
} from './logic.js';

const simulado = lerAgora(location.search);
const deslocamento = simulado ? simulado.getTime() - Date.now() : 0;
const agora = () => new Date(Date.now() + deslocamento);

const $ = (id) => document.getElementById(id);
const dois = (n) => String(n).padStart(2, '0');

const TITULOS = {
  antes: 'Faltam pra sair de férias',
  durante: 'Faltam pra voltar',
  depois: 'Acabou a festa. Bem-vindo de volta.',
};
const ROTULOS = {
  antes: 'Rumo às férias',
  durante: 'Férias consumidas',
  depois: 'Férias concluídas',
};

function tick() {
  const t = agora();
  const estado = estadoEm(t);
  document.body.dataset.estado = estado;
  $('estado-titulo').textContent = TITULOS[estado];

  const p = partes(restanteMs(t));
  $('dias').textContent = dois(p.dias);
  $('horas').textContent = dois(p.horas);
  $('minutos').textContent = dois(p.minutos);
  $('segundos').textContent = dois(p.segundos);
  $('contador').hidden = estado === 'depois';

  const pct = progresso(t) * 100;
  $('barra-preenchida').style.setProperty('--pct', `${pct}%`);
  $('barra-pct').textContent = `${pct.toFixed(2).replace('.', ',')}%`;
  $('barra-rotulo').textContent = ROTULOS[estado];
  document.querySelector('[role="progressbar"]').setAttribute('aria-valuenow', pct.toFixed(0));

  $('botao-whatsapp').href = linkWhatsApp(t);
}

tick();
setInterval(tick, 1000);
