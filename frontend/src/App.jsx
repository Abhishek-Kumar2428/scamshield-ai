import { useEffect, useRef, useState } from 'react';
import { ShieldCheck } from 'lucide-react';
import InputPanel from './components/InputPanel.jsx';
import Results from './components/Results.jsx';
import { generateAll, uploadScreenshot } from './api.js';

export default function App() {
  const [values, setValues] = useState({ language: 'hi', inputType: 'text', text: '', file: null });
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [result, setResult] = useState(null);
  const headingRef = useRef(null);

  function update(patch) {
    setValues((current) => ({ ...current, ...patch }));
  }

  // After results arrive, move focus to the results heading so keyboard and screen reader users land there
  useEffect(() => {
    if (result && headingRef.current) headingRef.current.focus();
  }, [result]);

  async function onGenerate() {
    setLoading(true);
    setError('');
    setResult(null);
    try {
      if (values.inputType === 'image') {
        await uploadScreenshot(values.file, values.language);
        // The server currently always answers with an error for screenshots
        setError('Screenshots are not supported yet.');
      } else {
        setResult(await generateAll(values));
      }
    } catch (problem) {
      setError(problem.message);
    } finally {
      setLoading(false);
    }
  }

  return (
    <>
      <header className="site-header">
        <div className="wrap header-inner">
          <ShieldCheck size={36} aria-hidden="true" />
          <div>
            <h1>ScamStudio AI</h1>
            <p>Turn a scam message into a Hindi and English awareness carousel and poster.</p>
          </div>
          <span className="badge">EnfoldAI</span>
        </div>
      </header>

      <main className="wrap layout">
        <InputPanel
          values={values}
          onChange={update}
          onGenerate={onGenerate}
          loading={loading}
          disabledReason=""
          error={error}
        />
        <section className="panel" aria-labelledby="results-heading" aria-live="polite">
          <h2 id="results-heading" tabIndex={-1} ref={headingRef}>Results</h2>
          {loading && <p className="loading">Generating your carousel and poster…</p>}
          {!loading && !result && <p className="muted">Your analysis, carousel and poster will appear here.</p>}
          {result && <Results result={result} />}
        </section>
      </main>

      <footer className="wrap site-footer">
        <p>Official help: call 1930 · cybercrime.gov.in · Chakshu on Sanchar Saathi (sancharsaathi.gov.in)</p>
      </footer>
    </>
  );
}
