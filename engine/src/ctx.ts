import {createContext, useContext} from 'react';
import {DEFAULT_THEME, type Theme} from './types';

export type Ctx = {theme: Required<Theme>; lang: string};
export const StudioCtx = createContext<Ctx>({theme: DEFAULT_THEME, lang: 'pt-BR'});
export const useStudio = () => useContext(StudioCtx);
