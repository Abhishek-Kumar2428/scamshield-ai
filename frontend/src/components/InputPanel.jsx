import { useEffect, useState } from 'react';
import { Sparkles } from 'lucide-react';
import { SAMPLES } from '../samples.js';

const MAX_IMAGE_BYTES = 5 * 1024 * 1024; // same limit as the server
const IMAGE_TYPES = ['image/png', 'image/jpeg'];

export default function InputPanel({ values, onChange, onGenerate, loading, disabledReason, error, notice, preview, t }) {
  const { language, inputType, text, file } = values;
  const languages = [
    { value: 'hi', label: t.outputHindi },
    { value: 'en', label: t.outputEnglish },
  ];
  const inputTypes = [
    { value: 'text', label: t.typePasted },
    { value: 'news', label: t.typeNews },
    { value: 'image', label: t.typeScreenshot },
  ];
  const [previewUrl, setPreviewUrl] = useState('');
  const [fileError, setFileError] = useState('');

  // Show a preview of the chosen screenshot, and release it when it changes.
  useEffect(() => {
    if (!file) {
      setPreviewUrl('');
      return undefined;
    }
    const url = URL.createObjectURL(file);
    setPreviewUrl(url);
    return () => URL.revokeObjectURL(url);
  }, [file]);

  function handleFile(event) {
    const chosen = event.target.files && event.target.files[0];
    setFileError('');
    if (!chosen) {
      onChange({ file: null });
      return;
    }
    if (!IMAGE_TYPES.includes(chosen.type)) {
      setFileError(t.badImage);
      onChange({ file: null });
      return;
    }
    if (chosen.size > MAX_IMAGE_BYTES) {
      setFileError(t.tooLarge);
      onChange({ file: null });
      return;
    }
    onChange({ file: chosen });
  }

  function handleSample(event) {
    const sample = SAMPLES.find((s) => s.id === event.target.value);
    if (sample) {
      setFileError('');
      onChange({ text: sample.text, inputType: sample.inputType, file: null });
    }
  }

  const isImage = inputType === 'image';
  const hasInput = isImage ? Boolean(file) : text.trim().length > 0;
  const blockedReason = disabledReason || (!hasInput ? (isImage ? t.chooseScreenshotFirst : t.enterTextFirst) : '');

  return (
    <section className="panel" aria-labelledby="input-heading">
      <h2 id="input-heading">{t.yourMessage}</h2>

      <div className="row">
        <div className="field">
          <label htmlFor="language">{t.outputLanguage}</label>
          <select id="language" value={language} onChange={(e) => onChange({ language: e.target.value })}>
            {languages.map((l) => (
              <option key={l.value} value={l.value}>{l.label}</option>
            ))}
          </select>
        </div>
        <div className="field">
          <label htmlFor="input-type">{t.inputType}</label>
          <select id="input-type" value={inputType} onChange={(e) => onChange({ inputType: e.target.value })}>
            {inputTypes.map((t) => (
              <option key={t.value} value={t.value}>{t.label}</option>
            ))}
          </select>
        </div>
      </div>

      <div className="field">
        <label htmlFor="sample">{t.trySample}</label>
        <select id="sample" value="" onChange={handleSample}>
          <option value="">{t.chooseSample}</option>
          {SAMPLES.map((s) => (
            <option key={s.id} value={s.id}>{t.sampleLabels[s.id] || s.label}</option>
          ))}
        </select>
      </div>

      {isImage ? (
        <div className="field">
          <label htmlFor="screenshot">{t.screenshot}</label>
          <input id="screenshot" type="file" accept="image/png,image/jpeg" onChange={handleFile} aria-describedby="screenshot-help" />
          <p id="screenshot-help" className="help">{t.screenshotHelp}</p>
          {fileError && <p className="error-text" role="alert">{fileError}</p>}
          {previewUrl && <img className="preview" src={previewUrl} alt={t.previewAlt} />}
        </div>
      ) : (
        <div className="field">
          <label htmlFor="message">{inputType === 'news' ? t.newsText : t.messageText}</label>
          <textarea
            id="message"
            rows={8}
            value={text}
            onChange={(e) => onChange({ text: e.target.value })}
            placeholder={t.placeholder}
          />
        </div>
      )}

      <button type="button" className="primary" onClick={onGenerate} disabled={loading || Boolean(blockedReason)} aria-describedby="generate-note">
        <Sparkles size={20} aria-hidden="true" />
        {loading ? (isImage ? t.reading : t.generating) : (isImage ? t.readScreenshot : t.generate)}
      </button>
      <p id="generate-note" className="help">{blockedReason}</p>

      {notice && <p className="note" role="status">{notice}</p>}
      {preview && (
        <img className="preview" src={`data:${preview.mime_type};base64,${preview.data_base64}`} alt={t.blurredAlt} />
      )}
      {error && <p className="error-box" role="alert">{error}</p>}
    </section>
  );
}
