import { useRef, useState } from 'react';
import { Copy, Download, Film } from 'lucide-react';
import { generateReel } from '../api.js';
import './results.css';

const TABS = [
  { id: 'analysis', label: 'Analysis' },
  { id: 'carousel', label: 'Carousel' },
  { id: 'poster', label: 'Poster' },
];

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

function AnalysisView({ result }) {
  const a = result.analysis;
  return (
    <div>
      <dl className="facts">
        <div className="fact"><dt>Scam type</dt><dd>{a.scam_type}</dd></div>
        <div className="fact"><dt>Risk level</dt><dd>{a.risk_level}</dd></div>
        <div className="fact"><dt>Confidence</dt><dd>{a.confidence}</dd></div>
      </dl>
      {a.uncertainty_note && <p className="note">{a.uncertainty_note}</p>}
      <div className="block"><h3>Summary</h3><p>{a.summary}</p></div>
      <List title="Warning signs" items={a.warning_signs} />
      <List title="Safe actions" items={a.safe_actions} />
      <div className="block"><h3>Takeaway</h3><p>{a.takeaway}</p></div>
      <div className="block"><h3>Who this affects</h3><p>{a.target_audience}</p></div>
      <List title="Official help" items={a.official_resources} />
      <div className="block">
        <h3>What was analyzed</h3>
        <p className="help">Personal details were removed and links were made unclickable first.</p>
        <p className="cleaned">{result.cleaned_text}</p>
      </div>
    </div>
  );
}

function CarouselView({ result, setStatus }) {
  const { carousel, caption } = result;
  const lang = carousel.language;
  const [reel, setReel] = useState(null);
  const [reelBusy, setReelBusy] = useState(false);

  async function makeReel() {
    setReelBusy(true);
    setStatus('Creating the reel…');
    try {
      setReel(await generateReel({ text: result.cleaned_text, language: lang }));
      setStatus('Reel ready.');
    } catch (problem) {
      setStatus(problem.message);
    } finally {
      setReelBusy(false);
    }
  }

  function saveAll() {
    carousel.slides.forEach((slide, i) => {
      // Small gap between downloads so the browser accepts all of them
      setTimeout(() => downloadImage(slide, `scamshield-slide-${i + 1}-${lang}.png`), i * 300);
    });
    setStatus('Downloading all 5 slides. Your browser may ask to allow multiple downloads.');
  }

  async function copyCaption() {
    setStatus((await copyText(caption)) ? 'Caption copied.' : 'Could not copy. Select the text and copy it yourself.');
  }

  return (
    <div>
      <div className="actions">
        <button type="button" onClick={saveAll}><Download size={18} aria-hidden="true" />Download all slides</button>
        <button type="button" onClick={copyCaption}><Copy size={18} aria-hidden="true" />Copy caption</button>
        <button type="button" onClick={makeReel} disabled={reelBusy}><Film size={18} aria-hidden="true" />{reelBusy ? 'Creating reel…' : 'Create reel (GIF)'}</button>
      </div>
      {reel && (
        <div className="slide">
          <img src={dataUrl(reel.gif)} alt={reel.alt_text} />
          <button type="button" onClick={() => downloadImage(reel.gif, `scamshield-reel-${lang}.gif`)}>
            <Download size={18} aria-hidden="true" />Download reel (GIF)
          </button>
        </div>
      )}
      <ul className="slides" style={{ listStyle: 'none', padding: 0 }}>
        {carousel.slides.map((slide, i) => (
          <li key={slide.filename} className="slide">
            <img src={dataUrl(slide)} alt={carousel.alt_text[i].replace(/^slide_\d+\.png:\s*/, '')} />
            <button type="button" onClick={() => downloadImage(slide, `scamshield-slide-${i + 1}-${lang}.png`)}>
              <Download size={18} aria-hidden="true" />Download slide {i + 1}
            </button>
          </li>
        ))}
      </ul>
    </div>
  );
}

function PosterView({ result, setStatus }) {
  const { poster } = result;
  const lang = poster.language;
  return (
    <div>
      <div className="actions">
        <button type="button" onClick={() => { downloadImage(poster.phone, `scamshield-poster-phone-${lang}.png`); setStatus('Phone poster downloaded.'); }}>
          <Download size={18} aria-hidden="true" />Download phone poster
        </button>
        <button type="button" onClick={() => { downloadImage(poster.a4, `scamshield-poster-a4-${lang}.png`); setStatus('A4 poster downloaded.'); }}>
          <Download size={18} aria-hidden="true" />Download A4 poster
        </button>
      </div>
      <img className="poster-img" src={dataUrl(poster.phone)} alt={poster.alt_text} />
    </div>
  );
}

export default function Results({ result }) {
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
      <div className="tabs" role="tablist" aria-label="Results" onKeyDown={onKeyDown}>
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
        {active === 'analysis' && <AnalysisView result={result} />}
        {active === 'carousel' && <CarouselView result={result} setStatus={setStatus} />}
        {active === 'poster' && <PosterView result={result} setStatus={setStatus} />}
      </div>
      <p className="status" role="status">{status}</p>
    </div>
  );
}
