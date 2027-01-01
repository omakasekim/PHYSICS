import json
import re
import shutil
import subprocess
import unittest

from boltzmann.book import BoltzmannBookGenerator
from boltzmann.statistical_mechanics import N_A, BoltzmannStatisticalEngine


def use_page(actions):
    """Runs the script of the page with a small stand-in for the browser.

    actions is JavaScript; log(...) records a value. Returns the recorded values.
    """
    page = BoltzmannBookGenerator().generate_html()
    script = re.findall(r"<script>(.*?)</script>", page, re.S)[-1]
    fields = [dict(re.findall(r'([a-z]+)="([^"]*)"', tag)) for tag in re.findall(r"<input[^>]*>", page)]
    harness = """
        const fields = FIELDS, outputs = {}, typeset = [], seen = [];
        const elements = {};
        for (const f of fields) elements[f.id] = { ...f, defaultValue: f.value };
        elements['gas-select'] = { value: '0.0280134' };
        const document = { getElementById: id => elements[id] || (outputs[id] = outputs[id] || {}) };
        const window = { renderMathInElement: element => typeset.push(element.innerHTML) };
        const log = value => seen.push(value);
        """.replace("FIELDS", json.dumps(fields)) + script + """
        const type = (id, value, event) => {
            elements[id].value = value;
            new Function(...Object.keys(api), fields.find(f => f.id === id)[event])
                .call(elements[id], ...Object.values(api));
        };
        const shown = () => Object.values(outputs)[0].innerHTML;
        """
    names = re.findall(r"function (\w+)\(", script)
    harness = harness.replace("const type =", "const api = { " + ", ".join(names) + " };\n        const type =")
    done = subprocess.run(
        ["node", "-"], input=harness + actions + "\nconsole.log(JSON.stringify(seen));",
        capture_output=True, text=True, check=True,
    )
    return json.loads(done.stdout)


def lines(text):
    return [line.strip() for line in text.replace("&middot;", "·").split("<br>")]


@unittest.skipUnless(shutil.which("node"), "needs Node.js to run the script of the page")
class TestInteractivePage(unittest.TestCase):
    def test_first_result_is_what_the_script_computes(self):
        page = BoltzmannBookGenerator().generate_html()
        printed = re.search(r'id="boltzmann-output">(.*?)</div>', page, re.S)[1]
        computed = use_page("type('temp-num', elements['temp-num'].value, 'oninput'); log(shown());")[0]
        self.assertEqual(lines(printed), lines(computed))

    def test_formulas_are_typeset_again_after_a_change(self):
        typeset, output = use_page("type('temp-num', '777', 'oninput'); log(typeset); log(shown());")
        self.assertEqual(typeset, [output])
        # Every command in the formulas kept its backslash
        for formula in re.findall(r"\$(.*?)\$", output):
            self.assertNotRegex(formula, r"(?<![\\a-zA-Z])(Delta|lambda|langle|text|hbar)")

    def test_numbers_outside_the_limits_are_not_used(self):
        page = BoltzmannBookGenerator().generate_html()
        limits = re.search(r'id="temp-num" min="(.*?)" max="(.*?)"', page).groups()
        for limit, beyond in zip(limits, ("-1e6", "1e6")):
            at_limit, outside, corrected = use_page(f"""
                type('temp-num', '{limit}', 'oninput'); log(shown());
                type('temp-num', '{beyond}', 'oninput'); log(shown());
                type('temp-num', '{beyond}', 'onchange'); log(Number(elements['temp-num'].value));
            """)
            self.assertEqual(at_limit, outside)
            self.assertEqual(corrected, float(limit))

    def test_page_and_engine_agree(self):
        output = use_page("elements['gas-select'].value = '0.0040026'; type('temp-num', '77', 'oninput'); log(shown());")[0]
        speeds = BoltzmannStatisticalEngine.characteristic_speeds(77.0, 0.0040026 / N_A)
        for speed in speeds.values():
            self.assertIn(f"{speed:.1f} m/s", output)

    def test_changing_the_gas_keeps_the_temperature(self):
        before, after = use_page("""
            type('temp-num', '305', 'oninput'); log(shown());
            elements['temp-slider'].value = '310';  // a browser moves the slider to its next step
            new Function('syncTemp', 'document', %r)(syncTemp, document); log(shown());
        """ % re.search(r'id="gas-select" onchange="(.*?)"', BoltzmannBookGenerator().generate_html())[1])
        self.assertEqual(before, after)

if __name__ == "__main__":
    unittest.main()
