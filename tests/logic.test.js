import { test } from 'node:test';
import assert from 'node:assert/strict';
import {
  DATAS, estadoEm, restanteMs, partes, progresso,
  porExtenso, mensagem, linkWhatsApp, lerAgora, personagemEm,
} from '../logic.js';

const d = (iso) => new Date(iso);
const H = 3600e3, D = 24 * H, M = 60e3;

test('estadoEm cobre as três fases e as bordas', () => {
  assert.equal(estadoEm(d('2026-12-17T12:00:00-03:00')), 'antes');
  assert.equal(estadoEm(DATAS.saida), 'durante');
  assert.equal(estadoEm(d('2026-12-25T10:00:00-03:00')), 'durante');
  assert.equal(estadoEm(DATAS.volta), 'depois');
});

test('restanteMs aponta para o próximo marco', () => {
  assert.equal(restanteMs(d('2026-12-18T16:00:00-03:00')), H);
  assert.equal(restanteMs(d('2027-01-04T08:00:00-03:00')), D);
  assert.equal(restanteMs(d('2027-02-01T00:00:00-03:00')), 0);
});

test('partes decompõe ms', () => {
  assert.deepEqual(partes(D + 2 * H + 3 * M + 4000),
    { dias: 1, horas: 2, minutos: 3, segundos: 4 });
  assert.deepEqual(partes(-5), { dias: 0, horas: 0, minutos: 0, segundos: 0 });
});

test('progresso por fase', () => {
  assert.equal(progresso(d('2026-12-01T00:00:00-03:00')), 0);
  assert.equal(progresso(DATAS.inicio), 0);
  const meioAntes = new Date((DATAS.inicio.getTime() + DATAS.saida.getTime()) / 2);
  assert.equal(progresso(meioAntes), 0.5);
  assert.equal(progresso(DATAS.saida), 0);
  const meioFerias = new Date((DATAS.saida.getTime() + DATAS.volta.getTime()) / 2);
  assert.equal(progresso(meioFerias), 0.5);
  assert.equal(progresso(DATAS.volta), 1);
});

test('porExtenso com singular/plural e omissões', () => {
  assert.equal(porExtenso(3 * D + 5 * H), '3 dias e 5 horas');
  assert.equal(porExtenso(1 * D + 1 * H), '1 dia e 1 hora');
  assert.equal(porExtenso(2 * D), '2 dias');
  assert.equal(porExtenso(5 * H + 30 * M), '5 horas');
  assert.equal(porExtenso(42 * M), '42 minutos');
  assert.equal(porExtenso(1 * M), '1 minuto');
  assert.equal(porExtenso(20e3), 'menos de 1 minuto');
});

test('mensagem por estado', () => {
  assert.equal(mensagem(d('2026-12-18T12:00:00-03:00')),
    'Carlão, faltam 5 horas pra você sair de férias, mas preciso resolver um negócio urgente');
  assert.equal(mensagem(d('2027-01-03T08:00:00-03:00')),
    'Carlão, faltam 2 dias pra você voltar, porém gostaria de matar a saudade *w*');
  assert.equal(mensagem(DATAS.volta),
    'Carlão, bem-vindo de volta! Já tenho uma lista de coisas pra você');
});

test('linkWhatsApp codifica a mensagem', () => {
  const agora = DATAS.volta;
  assert.equal(linkWhatsApp(agora),
    'https://wa.me/5512988342560?text=' + encodeURIComponent(mensagem(agora)));
});

test('lerAgora aceita ISO com e sem fuso, ignora inválido', () => {
  assert.equal(lerAgora('?agora=2026-12-25T10:00').getTime(),
    d('2026-12-25T10:00:00-03:00').getTime());
  assert.equal(lerAgora('?agora=2026-12-25T10:00:00Z').getTime(),
    d('2026-12-25T10:00:00Z').getTime());
  assert.equal(lerAgora('?agora=banana'), null);
  assert.equal(lerAgora(''), null);
});

test('personagemEm troca para a mala nas 2 horas antes da saída', () => {
  assert.equal(personagemEm(d('2026-12-18T14:59:59-03:00')), 'trabalhando');
  assert.equal(personagemEm(d('2026-12-18T15:00:00-03:00')), 'mala');
  assert.equal(personagemEm(d('2026-12-18T16:59:59-03:00')), 'mala');
  assert.equal(personagemEm(DATAS.saida), 'ferias');
  assert.equal(personagemEm(d('2027-01-05T07:59:59-03:00')), 'ferias');
  assert.equal(personagemEm(DATAS.volta), 'trabalhando');
});
