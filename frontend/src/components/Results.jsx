import { useRef, useState } from 'react';
import { Copy, Download, Film } from 'lucide-react';
import { generateReel } from '../api.js';
import { errorText } from '../i18n.js';
import './results.css';

const TAB_IDS = ['analysis', 'carousel', 'poster'];

const dataUrl = (image) => `data:${image.mime_type};base64,${image.data_base64}`;

function downloadImage(image, filename) {
  const link = document.createElement('a');
  link.href = dataUrl(image);
  link.download = filename;
  document.body.appendChild(link);
  link.click();
  document.body.removeChild(link);
}

async function copyText(text) {
  try {
    await navigator.clipboard.writeText(text);
    return true;
  } catch {
    // Older browsers: fall back to a temporary text box
    const box = document.createElement('textarea');
    box.value = text;
    document.body.appendChild(box);
    box.select();
    const ok = document.execCommand('copy');
    document.body.removeChild(box);
    return ok;
  }
}

function List({ title, items }) {
  return (
    <div className="block">
      <h3>{title}</h3>
      <ul>{items.map((item) => <li key={item}>{item}</li>)}</ul>
    </div>
  );
}

function AnalysisView({ result, t }) {
  const a = result.display;
  return (
    <div>
      <dl className="facts">
        <div className="fact"><dt>{t.scamType}</dt><dd>{a.scam_type}</dd></div>
        <div className="fact"><dt>{t.riskLevel}</dt><dd>{a.risk_level}</dd></div>
        <div className="fact"><dt>{t.confidence}</dt><dd>{a.confidence}</dd></div>
      </dl>
      {a.uncertainty_note && <p className="note">{a.uncertainty_note}</p>}
      <div className="block"><h3>{t.summary}</h3><p>{a.summary}</p></div>
      <List title={t.warningSigns} items={a.warning_signs} />
      <List title={t.safeActions} items={a.safe_actions} />
      <div className="block"><h3>{t.takeaway}</h3><p>{a.takeaway}</p></div>
      <div className="block"><h3>{t.whoAffects}</h3><p>{a.target_audience}</p></div>
      <List title={t.officialHelp} items={a.official_resources} />
      <div className="block">
        <h3>{t.whatAnalyzed}</h3>
        <p className="help">{t.cleanedHelp}</p>
        <p className="cleaned">{result.cleaned_text}</p>
      </div>
    </div>
  );
}

function CarouselView({ result, setStatus, t }) {
  const { carousel, caption } = result;
  const lang = carousel.language;
  const [reel, setReel] = useState(null);
  const [reelBusy, setReelBusy] = useState(false);

  async function makeReel() {
    setReelBusy(true);
    setStatus(t.reelMaking);
    try {
      setReel(await generateReel({ text: result.cleaned_text, language: lang }));
      setStatus(t.reelReady);
    } catch (problem) {
      setStatus(errorText(problem, t));
    } finally {
      setReelBusy(false);
    }
  }

  function saveAll() {
    carousel.slides.forEach((slide, i) => {
      // Small gap between downloads so the browser accepts all of them
      setTimeout(() => downloadImage(slide, `scamshield-slide-${i + 1}-${lang}.png`), i * 300);
    });
    setStatus(t.downloadingAll);
  }

  async function copyCaption() {
    setStatus((await copyText(caption)) ? t.captionCopied : t.copyFailed);
  }

  return (
    <div>
      <div className="actions">
        <button type="button" onClick={saveAll}><Download size={18} aria-hidden="true" />{t.downloadAll}</button>
        <button type="button" onClick={copyCaption}><Copy size={18} aria-hidden="true" />{t.copyCaption}</button>
        <button type="button" onClick={makeReel} disabled={reelBusy}><Film size={18} aria-hidden="true" />{reelBusy ? t.creatingReel : t.createReel}</button>
      </div>
      {reel && (
        <div className="slide">
          <img src={dataUrl(reel.gif)} alt={reel.alt_text} />
          <button type="button" onClick={() => downloadImage(reel.gif, `scamshield-reel-${lang}.gif`)}>
            <Download size={18} aria-hidden="true" />{t.downloadReel}
          </button>
        </div>
      )}
      <ul className="slides" style={{ listStyle: 'none', padding: 0 }}>
        {carousel.slides.map((slide, i) => (
          <li key={slide.filename} className="slide">
            <img src={dataUrl(slide)} alt={carousel.alt_text[i].replace(/^slide_\d+\.png:\s*/, '')} />
            <button type="button" onClick={() => downloadImage(slide, `scamshield-slide-${i + 1}-${lang}.png`)}>
              <Download size={18} aria-hidden="true" />{t.downloadSlide(i + 1)}
            </button>
          </li>
        ))}
      </ul>
    </div>
  );
}

function PosterView({ result, setStatus, t }) {
  const { poster } = result;
  const lang = poster.language;
  return (
    <div>
      <div className="actions">
        <button type="button" onClick={() => { downloadImage(poster.phone, `scamshield-poster-phone-${lang}.png`); setStatus(t.phoneDownloaded); }}>
          <Download size={18} aria-hidden="true" />{t.downloadPhone}
        </button>
        <button type="button" onClick={() => { downloadImage(poster.a4, `scamshield-poster-a4-${lang}.png`); setStatus(t.a4Downloaded); }}>
          <Download size={18} aria-hidden="true" />{t.downloadA4}
        </button>
      </div>
      <img className="poster-img" src={dataUrl(poster.phone)} alt={poster.alt_text} />
    </div>
  );
}

export default function Results({ result, t }) {
  const TABS = TAB_IDS.map((id) => ({ id, label: t[id] }));
  const [active, setActive] = useState('analysis');
  const [status, setStatus] = useState('');
  const tabRefs = useRef({});

  // Arrow keys move between tabs, as screen reader users expect
  function onKeyDown(event) {
    const index = TABS.findIndex((t) => t.id === active);
    let next = index;
    if (event.key === 'ArrowRight') next = (index + 1) % TABS.length;
    else if (event.key === 'ArrowLeft') next = (index - 1 + TABS.length) % TABS.length;
    else return;
    event.preventDefault();
    setActive(TABS[next].id);
    tabRefs.current[TABS[next].id].focus();
  }

  return (
    <div>
      <div className="tabs" role="tablist" aria-label={t.resultsTabs} onKeyDown={onKeyDown}>
        {TABS.map((tab) => (
          <button
            key={tab.id}
            ref={(el) => { tabRefs.current[tab.id] = el; }}
            type="button"
            role="tab"
            id={`tab-${tab.id}`}
            className="tab"
            aria-selected={active === tab.id}
            aria-controls={`panel-${tab.id}`}
            tabIndex={active === tab.id ? 0 : -1}
            onClick={() => { setActive(tab.id); setStatus(''); }}
          >
            {tab.label}
          </button>
        ))}
      </div>
      <div role="tabpanel" id={`panel-${active}`} aria-labelledby={`tab-${active}`} tabIndex={0}>
        {active === 'analysis' && <AnalysisView result={result} t={t} />}
        {active === 'carousel' && <CarouselView result={result} setStatus={setStatus} t={t} />}
        {active === 'poster' && <PosterView result={result} setStatus={setStatus} t={t} />}
      </div>
      <p className="status" role="status">{status}</p>
    </div>
  );
}
