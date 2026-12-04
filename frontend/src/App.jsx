import { useState } from 'react';
import { ShieldCheck } from 'lucide-react';
import InputPanel from './components/InputPanel.jsx';

export default function App() {
  const [values, setValues] = useState({ language: 'hi', inputType: 'text', text: '', file: null });

  function update(patch) {
    setValues((current) => ({ ...current, ...patch }));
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
          onGenerate={() => {}}
          loading={false}
          disabledReason="Not connected to the server yet."
          error=""
        />
        <section className="panel" aria-labelledby="results-heading" aria-live="polite">
          <h2 id="results-heading">Results</h2>
          <p className="muted">Your analysis, carousel and poster will appear here.</p>
        </section>
      </main>

      <footer className="wrap site-footer">
        <p>Official help: call 1930 · cybercrime.gov.in · Chakshu on Sanchar Saathi (sancharsaathi.gov.in)</p>
      </footer>
    </>
  );
}
