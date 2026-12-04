\version "2.26.0"
\header { tagline = ##f }
\paper {
  paper-width = 240\mm  paper-height = 120\mm  indent = 0\mm
  top-margin = 2\mm  bottom-margin = 2\mm  left-margin = 2\mm  right-margin = 2\mm
  print-page-number = ##f  ragged-right = ##f  ragged-last-bottom = ##t
  score-system-spacing.basic-distance = #22
}
\layout { \context { \Score \remove "Bar_number_engraver" } }
% As written (WoO 59, opening)
\score {
  \new PianoStaff <<
    \new Staff { \clef treble \time 3/8 \partial 8 e''16\pp dis'' | e'' dis'' e'' b' d'' c'' | a'8 r16 c' e' a' | b'8 r16 e' gis' b' | c''8 r16 e' e'' dis'' \bar "" }
    \new Staff { \clef bass \time 3/8 \partial 8 r8 | r4. | a,16 e a r8. | e,16 e gis r8. | a,16 e a r8. \bar "" }
  >>
}
% The same right hand, doubled into 6/8, over the left hand the Havana section plays
\score {
  \new PianoStaff <<
    \new Staff { \clef treble \time 6/8 \partial 4 e''8 dis'' | e'' dis'' e'' b' d'' c'' | \acciaccatura g'8 a'4 r8 c'8 e' a' | b'4 r8 e'8 gis' b' | c''4 r8 e'8 e'' dis'' \bar "" }
    \new Staff { \clef bass \time 6/8 \partial 4 r4 | <a,, a,>4 <e c'>8 q4 e8 | <a,, a,>4 <e c'>8 q4 f,8 | <e,, e,>4 <gis b>8 q4 gis,8 | <a,, a,>4 <e c'>8 q4 e8 \bar "" }
  >>
}
