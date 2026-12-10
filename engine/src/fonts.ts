// Free Google Fonts loaded at render time. Map a name used in timeline.json to its CSS family.
import {loadFont as anton} from '@remotion/google-fonts/Anton';
import {loadFont as archivoBlack} from '@remotion/google-fonts/ArchivoBlack';
import {loadFont as bebas} from '@remotion/google-fonts/BebasNeue';
import {loadFont as caveat} from '@remotion/google-fonts/Caveat';
import {loadFont as inter} from '@remotion/google-fonts/Inter';
import {loadFont as jetbrains} from '@remotion/google-fonts/JetBrainsMono';
import {loadFont as montserrat} from '@remotion/google-fonts/Montserrat';
import {loadFont as poppins} from '@remotion/google-fonts/Poppins';
import {loadFont as spaceGrotesk} from '@remotion/google-fonts/SpaceGrotesk';
import {loadFont as dmSerif} from '@remotion/google-fonts/DMSerifDisplay';

const sub = {subsets: ['latin', 'latin-ext'] as ('latin' | 'latin-ext')[]};

export const FONTS: Record<string, string> = {
  Anton: anton('normal', sub).fontFamily,
  'Archivo Black': archivoBlack('normal', sub).fontFamily,
  'Bebas Neue': bebas('normal', sub).fontFamily,
  Caveat: caveat('normal', {...sub, weights: ['700']}).fontFamily,
  Inter: inter('normal', {...sub, weights: ['400', '600', '800', '900']}).fontFamily,
  'JetBrains Mono': jetbrains('normal', {...sub, weights: ['400', '700']}).fontFamily,
  Montserrat: montserrat('normal', {...sub, weights: ['600', '800', '900']}).fontFamily,
  Poppins: poppins('normal', {...sub, weights: ['500', '700', '800']}).fontFamily,
  'Space Grotesk': spaceGrotesk('normal', {...sub, weights: ['500', '700']}).fontFamily,
  'DM Serif Display': dmSerif('normal', sub).fontFamily,
};

const EMOJI = '"Segoe UI Emoji", "Apple Color Emoji", "Noto Color Emoji"';

export const font = (name?: string, fallback = 'Inter'): string => {
  const fam = FONTS[name ?? ''] ?? FONTS[fallback] ?? name ?? fallback;
  return `${fam}, ${EMOJI}, system-ui, sans-serif`;
};
