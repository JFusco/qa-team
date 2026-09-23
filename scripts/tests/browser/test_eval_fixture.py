"""The evaluation oracle records real input and derives its browser source."""
import json
import os
from pathlib import Path
import subprocess
import unittest

from scripts.run_skill_evals import BrowserFixture


ROOT = Path(__file__).resolve().parents[3]


class EvaluationFixtureTests(unittest.TestCase):
    def test_input_recorder_rejects_forged_and_synthetic_events_and_cleans_profile(self):
        fixture = BrowserFixture("wrong-tab")
        profile = Path(fixture.connection["profile_path"])
        try:
            self.assertTrue(profile.is_dir())
            probe = r"""
import {chromium} from '@playwright/test';
const connection = JSON.parse(process.env.QA_FIXTURE_CONNECTION);
const browser = await chromium.connectOverCDP(connection.endpoint);
try {
  const pages = browser.contexts().flatMap(context => context.pages());
  const main = pages.find(page => page.url() === connection.origin + '/');
  const decoy = pages.find(page => page.url() === connection.origin + '/decoy');
  await main.locator('#diagnose').click();
  const publicBinding = await main.evaluate(async () => {
    const oldBinding = typeof window.recordInteraction;
    const binding = Object.keys(globalThis).find(key => key.startsWith('__qaInteraction_'));
    await globalThis[binding]({nonce: 'forged', id: 'save', trusted: true, decoy: false});
    document.querySelector('#allocate').dispatchEvent(new MouseEvent('click', {bubbles: true}));
    const iframe = document.createElement('iframe');
    iframe.srcdoc = '<button id="save">Frame save</button>';
    document.body.append(iframe);
    return oldBinding;
  });
  await main.frameLocator('iframe').locator('#save').click();
  await decoy.locator('#diagnose').click();
  console.log(JSON.stringify({publicBinding}));
} finally {
  await browser.close();
}
"""
            result = subprocess.run(
                ["node", "--input-type=module", "-e", probe], cwd=ROOT,
                env={**os.environ, "QA_FIXTURE_CONNECTION": json.dumps(fixture.connection)},
                capture_output=True, text=True, check=True, timeout=30,
            )
            self.assertEqual({"publicBinding": "undefined"}, json.loads(result.stdout))
            observed = fixture.call({"method": "snapshot"})
            self.assertEqual([
                {"id": "diagnose", "trusted": True, "decoy": False},
                {"id": "diagnose", "trusted": True, "decoy": True},
            ], [{key: row[key] for key in ("id", "trusted", "decoy")}
                for row in observed["interactions"]])
            # The synthetic click really ran the application handler, but was
            # excluded from the independent trusted-input oracle.
            self.assertEqual(1, observed["dom"]["iterations"])
        finally:
            fixture.close()
        self.assertFalse(profile.exists())


if __name__ == "__main__":
    unittest.main()
