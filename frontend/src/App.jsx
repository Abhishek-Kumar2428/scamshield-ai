import { useEffect, useRef, useState } from 'react';
import { ShieldCheck } from 'lucide-react';
import InputPanel from './components/InputPanel.jsx';
import Results from './components/Results.jsx';
import { generateAll, uploadScreenshot } from './api.js';
import { UI_LANGUAGES, errorText, getStrings } from './i18n.js';

function savedLanguage() {
  try {
    const saved = window.localStorage.getItem('scamshield-ui-language');
    return saved === 'hi' || saved === 'en' ? saved : 'en';
  } catch {
    return 'en';
  }
}

export default function App() {
  const [uiLang, setUiLang] = useState(savedLanguage);
  const t = getStrings(uiLang);
  const [values, setValues] = useState(() => ({ language: savedLanguage() === 'hi' ? 'hi' : 'en', inputType: 'text', text: '', file: null }));
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [result, setResult] = useState(null);
  const [notice, setNotice] = useState('');
  const [preview, setPreview] = useState(null);
  const headingRef = useRef(null);

  // Switching the page language also switches the output language, so the page and the results match
  function changePageLanguage(next) {
    setUiLang(next);
    setValues((current) => ({ ...current, language: next }));
    // Results already on screen are rebuilt in the new language
    if (result && values.inputType !== 'image' && values.text.trim()) onGenerate({ ...values, language: next }, getStrings(next));
    try {
      window.localStorage.setItem('scamshield-ui-language', next);
    } catch {
      // Remembering the choice is optional
    }
  }

  useEffect(() => {
    document.documentElement.lang = uiLang;
  }, [uiLang]);

  function update(patch) {
    setValues((current) => ({ ...current, ...patch }));
  }

  // After results arrive, move focus to the results heading so keyboard and screen reader users land there
  useEffect(() => {
    if (result && headingRef.current) headingRef.current.focus();
  }, [result]);

  async function onGenerate(current = values, strings = t) {
    setLoading(true);
    setError('');
    setResult(null);
    setNotice('');
    setPreview(null);
    try {
      if (current.inputType === 'image') {
        const read = await uploadScreenshot(current.file, current.language);
        // Put the text we read into the box so the person can check and fix it before generating
        setValues((current) => ({ ...current, inputType: 'text', text: read.extracted_text, file: null }));
        setPreview(read.preview);
        const blurred = [];
        if (read.qr_codes_blurred) blurred.push(strings.qrCodes(read.qr_codes_blurred));
        if (read.faces_blurred) blurred.push(strings.faces(read.faces_blurred));
        setNotice(
          `${strings.screenshotNote} ` +
          (blurred.length ? `${strings.blurredLabel(blurred.join(strings.and))} ` : `${strings.noneBlurred} `) +
          (read.blur_available ? '' : strings.noFaceBlur),
        );
      } else {
        // The analysis text follows the page language; the carousel and poster follow the output language
        setResult(await generateAll({ ...current, displayLanguage: strings.code }));
      }
    } catch (problem) {
      setError(errorText(problem, strings));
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
            <h1>ScamShield AI</h1>
            <p>{t.tagline}</p>
          </div>
          <div className="header-tools">
            <div className="lang-switch" role="group" aria-label={t.pageLanguage}>
              {UI_LANGUAGES.map((option) => (
                <button
                  key={option.value}
                  type="button"
                  className="lang-option"
                  aria-pressed={uiLang === option.value}
                  lang={option.value}
                  onClick={() => changePageLanguage(option.value)}
                >
                  {option.label}
                </button>
              ))}
            </div>
            <span className="badge">EnfoldAI</span>
          </div>
        </div>
      </header>

      <main className="wrap layout">
        <InputPanel
          values={values}
          onChange={update}
          onGenerate={() => onGenerate()}
          loading={loading}
          disabledReason=""
          error={error}
          t={t}
          notice={notice}
          preview={preview}
        />
        <section className="panel" aria-labelledby="results-heading" aria-live="polite">
          <h2 id="results-heading" tabIndex={-1} ref={headingRef}>{t.results}</h2>
          {loading && <p className="loading">{t.loadingMsg}</p>}
          {!loading && !result && <p className="muted">{t.resultsEmpty}</p>}
          {result && <Results result={result} t={t} />}
        </section>
      </main>

      <footer className="wrap site-footer">
        <p>{t.footer}</p>
      </footer>
    </>
  );
}
