// Smoke test: the JavaScript app against lampos's fake lamp (no hardware, no pairing).  cd examples/lamp-only/js && npm test
import test from 'node:test';
import assert from 'node:assert/strict';
import { setTimeout as sleep } from 'node:timers/promises';
import { FakeLamp } from 'lampos/testing';
import { run } from '../app.mjs';

test('the app drives the fake lamp', async () => {
  const fake = await FakeLamp.start({ grants: 'all' });
  try {
    const lamp = await fake.connect();
    await run(lamp, { stay: false });
    assert.match(fake.asked('say')[0].text, /^Hello/);
    assert.equal(fake.asked('gesture')[0].name, 'greeting');
    assert.equal(fake.asked('light')[0].colour, 'warm');
    assert.equal(fake.asked('look').length, 2);
    await fake.emit('person.facing', { facing: true });
    await sleep(200);
    assert.deepEqual(fake.asked('gesture').map((g) => g.name), ['greeting', 'nod']);
  } finally {
    await fake.stop();
  }
});

test('a refusal is handled, not thrown', async () => {
  const fake = await FakeLamp.start({ grants: 'all' });
  try {
    fake.refuseNext('say', 'private', 'the lamp is private');
    const lamp = await fake.connect();
    await run(lamp, { stay: false });
    assert.ok(fake.asked('gesture').length >= 1);
  } finally {
    await fake.stop();
  }
});
