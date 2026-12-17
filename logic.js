export const DATAS = {
  inicio: new Date('2026-12-03T15:00:00-03:00'),
  saida: new Date('2026-12-18T17:00:00-03:00'),
  volta: new Date('2027-01-05T08:00:00-03:00'),
};

export const WHATSAPP = '5512988342560';

const MIN = 60e3, HORA = 60 * MIN;

export function estadoEm(agora) {
  if (agora < DATAS.saida) return 'antes';
  if (agora < DATAS.volta) return 'durante';
  return 'depois';
}

export function restanteMs(agora) {
  const estado = estadoEm(agora);
  if (estado === 'antes') return DATAS.saida - agora;
  if (estado === 'durante') return DATAS.volta - agora;
  return 0;
}

export function partes(ms) {
  const t = Math.max(0, Math.floor(ms / 1000));
  return {
    dias: Math.floor(t / 86400),
    horas: Math.floor((t % 86400) / 3600),
    minutos: Math.floor((t % 3600) / 60),
    segundos: t % 60,
  };
}

const fracao = (agora, de, ate) =>
  Math.min(1, Math.max(0, (agora - de) / (ate - de)));

export function progresso(agora) {
  const estado = estadoEm(agora);
  if (estado === 'antes') return fracao(agora, DATAS.inicio, DATAS.saida);
  if (estado === 'durante') return fracao(agora, DATAS.saida, DATAS.volta);
  return 1;
}

const plural = (n, um, varios) => `${n} ${n === 1 ? um : varios}`;

export function porExtenso(ms) {
  if (ms < MIN) return 'menos de 1 minuto';
  const { dias, horas, minutos } = partes(ms);
  if (ms < HORA) return plural(minutos, 'minuto', 'minutos');
  const pedacos = [];
  if (dias) pedacos.push(plural(dias, 'dia', 'dias'));
  if (horas) pedacos.push(plural(horas, 'hora', 'horas'));
  return pedacos.join(' e ');
}

export function mensagem(agora) {
  const estado = estadoEm(agora);
  const x = porExtenso(restanteMs(agora));
  if (estado === 'antes')
    return `Carlão, faltam ${x} pra você sair de férias, mas preciso resolver um negócio urgente`;
  if (estado === 'durante')
    return `Carlão, faltam ${x} pra você voltar, porém gostaria de matar a saudade *w*`;
  return 'Carlão, bem-vindo de volta! Já tenho uma lista de coisas pra você';
}

export function linkWhatsApp(agora) {
  return `https://wa.me/${WHATSAPP}?text=${encodeURIComponent(mensagem(agora))}`;
}

export function lerAgora(search) {
  const valor = new URLSearchParams(search).get('agora');
  if (!valor) return null;
  const temFuso = /(Z|[+-]\d{2}:?\d{2})$/.test(valor);
  const data = new Date(temFuso ? valor : `${valor}${valor.length === 16 ? ':00' : ''}-03:00`);
  return Number.isNaN(data.getTime()) ? null : data;
}

export const TRANSICAO_MS = 2 * HORA;

export function personagemEm(agora) {
  const estado = estadoEm(agora);
  if (estado === 'durante') return 'ferias';
  if (estado === 'antes' && restanteMs(agora) <= TRANSICAO_MS) return 'mala';
  return 'trabalhando';
}
