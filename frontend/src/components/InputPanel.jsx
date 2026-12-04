import { useEffect, useState } from 'react';
import { Sparkles } from 'lucide-react';
import { SAMPLES } from '../samples.js';

const MAX_IMAGE_BYTES = 5 * 1024 * 1024; // same limit as the server
const IMAGE_TYPES = ['image/png', 'image/jpeg'];

export const LANGUAGES = [
  { value: 'hi', label: 'Hindi (हिन्दी)' },
  { value: 'en', label: 'English' },
];

export const INPUT_TYPES = [
  { value: 'text', label: 'Pasted message' },
  { value: 'news', label: 'News or advisory text' },
  { value: 'image', label: 'Screenshot (PNG, JPG, JPEG)' },
];

export default function InputPanel({ values, onChange, onGenerate, loading, disabledReason, error, notice, preview }) {
  const { language, inputType, text, file } = values;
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
      setFileError('Please choose a PNG, JPG or JPEG image.');
      onChange({ file: null });
      return;
    }
    if (chosen.size > MAX_IMAGE_BYTES) {
      setFileError('The image is too large. The maximum is 5 MB.');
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
  const blockedReason = disabledReason || (!hasInput ? (isImage ? 'Choose a screenshot first.' : 'Enter some text first.') : '');

  return (
    <section className="panel" aria-labelledby="input-heading">
      <h2 id="input-heading">Your message</h2>

      <div className="row">
        <div className="field">
          <label htmlFor="language">Output language</label>
          <select id="language" value={language} onChange={(e) => onChange({ language: e.target.value })}>
            {LANGUAGES.map((l) => (
              <option key={l.value} value={l.value}>{l.label}</option>
            ))}
          </select>
        </div>
        <div className="field">
          <label htmlFor="input-type">Input type</label>
          <select id="input-type" value={inputType} onChange={(e) => onChange({ inputType: e.target.value })}>
            {INPUT_TYPES.map((t) => (
              <option key={t.value} value={t.value}>{t.label}</option>
            ))}
          </select>
        </div>
      </div>

      <div className="field">
        <label htmlFor="sample">Try a sample (made-up, safe to use)</label>
        <select id="sample" value="" onChange={handleSample}>
          <option value="">Choose a sample…</option>
          {SAMPLES.map((s) => (
            <option key={s.id} value={s.id}>{s.label}</option>
          ))}
        </select>
      </div>

      {isImage ? (
        <div className="field">
          <label htmlFor="screenshot">Screenshot</label>
          <input id="screenshot" type="file" accept="image/png,image/jpeg" onChange={handleFile} aria-describedby="screenshot-help" />
          <p id="screenshot-help" className="help">PNG, JPG or JPEG, up to 5 MB. QR codes and faces are blurred, then the text is read and shown for you to check.</p>
          {fileError && <p className="error-text" role="alert">{fileError}</p>}
          {previewUrl && <img className="preview" src={previewUrl} alt="Preview of the screenshot you chose" />}
        </div>
      ) : (
        <div className="field">
          <label htmlFor="message">{inputType === 'news' ? 'News or advisory text' : 'Message text'}</label>
          <textarea
            id="message"
            rows={8}
            value={text}
            onChange={(e) => onChange({ text: e.target.value })}
            placeholder="Paste the message here. Personal details are removed before anything is analyzed."
          />
        </div>
      )}

      <button type="button" className="primary" onClick={onGenerate} disabled={loading || Boolean(blockedReason)} aria-describedby="generate-note">
        <Sparkles size={20} aria-hidden="true" />
        {loading ? (isImage ? 'Reading…' : 'Generating…') : (isImage ? 'Read screenshot' : 'Generate')}
      </button>
      <p id="generate-note" className="help">{blockedReason}</p>

      {notice && <p className="note" role="status">{notice}</p>}
      {preview && (
        <img className="preview" src={`data:${preview.mime_type};base64,${preview.data_base64}`} alt="Your screenshot after QR codes and faces were blurred" />
      )}
      {error && <p className="error-box" role="alert">{error}</p>}
    </section>
  );
}
