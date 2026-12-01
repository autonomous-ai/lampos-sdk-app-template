// A minimal lamp app in JavaScript: connect, say, gesture, light, look, react to a face, handle refusals.
// Run it (a lamp must be paired: see README.md):   cd examples/lamp-only/js && npm start [-- --once]
import { fileURLToPath } from 'node:url';
import { Lamp, LampError } from 'lampos';

// Run one lamp call. A refusal is normal (the lamp is the person's): say so and carry on.
async function politely(what, call) {
  try {
    const answer = await call();
    console.log(`ok: ${what}`); // the lamp took it
    return answer;
  } catch (refused) {
    if (!(refused instanceof LampError)) throw refused;
    console.log(`not now (${what}): ${refused.message}`); // refused.code: no_grant, rate, busy, private, quiet_hours...
    return null;
  }
}

export async function run(lamp, { stay = true } = {}) {
  console.log('grants:', [...lamp.grants].sort());
  await politely('say', () => lamp.say('Hello, I am your app.', { wait: true }));
  await politely('gesture', () => lamp.gesture('greeting', { wait: true }));
  await politely('light', () => lamp.light('warm', 3, 3000));
  await politely('look', () => lamp.withLease(['body'], async () => { // a look needs the body
    await lamp.look({ yaw: 20, pitch: 5 }, { wait: true });
    await lamp.look('ahead', { wait: true });
  }, { forMs: 10_000, why: 'template app' }));
  await politely('on person.facing', () => lamp.on('person.facing', async (event) => { // needs the `look` grant
    if (event.facing) await politely('gesture', () => lamp.gesture('nod'));
  }));
  console.log(stay ? 'listening for person.facing; Ctrl-C to stop' : 'done');
  if (stay) await lamp.closed();
}

if (process.argv[1] === fileURLToPath(import.meta.url)) {
  const lamp = await Lamp.connect(); // the lamp this computer is paired with
  await run(lamp, { stay: !process.argv.includes('--once') }); // --once: do the calls, then exit
  await lamp.close();
}
