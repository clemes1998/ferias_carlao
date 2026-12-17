import {
  estadoEm, restanteMs, partes, progresso, linkWhatsApp, lerAgora, personagemEm,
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
const PERSONAGENS = {
  trabalhando: ['assets/img/carlao-trabalhando.webp', 'Carlão trabalhando no notebook'],
  mala: ['assets/img/carlao-mala.webp', 'Carlão com a mala e a câmera, pronto pra viajar'],
  ferias: ['assets/img/carlao-ferias.webp', 'Carlão de férias tomando água de coco'],
};
let personagemAtual = null;

const ROTULOS = {
  antes: 'Rumo às férias',
  durante: 'Férias consumidas',
  depois: 'Férias concluídas',
};

function tick() {
  const t = agora();
  const estado = estadoEm(t);
  document.body.dataset.estado = estado;
  const personagem = personagemEm(t);
  $('estado-titulo').textContent =
    personagem === 'mala' ? 'Mala pronta! Faltam pra sair de férias' : TITULOS[estado];
  if (personagem !== personagemAtual) {
    const [src, alt] = PERSONAGENS[personagem];
    const img = $('personagem');
    img.src = src;
    img.alt = alt;
    personagemAtual = personagem;
  }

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
