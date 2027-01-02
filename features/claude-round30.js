/* ======================= Claude polish (2026-11-24): one calm icon language =======================
   Owner 11/24: "the buttons look like a cheap app". Colourful emoji used as interface icons (buttons, tool tiles,
   section titles) are drawn as thin single-colour line icons in the button's own text colour instead. The emoji
   character stays in the text (screen readers already skip it via aria-hidden, copy/paste and tests see the same
   words); only its picture changes. Emoji that are content — pets, moods, food — are not in the map and stay as
   they are. Standalone ✏️ edit buttons become a round outlined pencil. */
const PD_IC={
 edit:'M12 20h9M16.5 3.5a2.1 2.1 0 0 1 3 3L7 19l-4 1 1-4Z',
 coin:'M12 21a9 9 0 1 0 0-18 9 9 0 0 0 0 18ZM14.8 8.9c-.6-.8-1.6-1.2-2.8-1.2-1.6 0-2.7.8-2.7 2 0 2.9 5.7 1.5 5.7 4.5 0 1.3-1.3 2.2-3 2.2-1.3 0-2.4-.5-3-1.4M12 6v1.7M12 16.4V18',
 basket:'M3.5 10h17l-1.6 9.2a1.5 1.5 0 0 1-1.5 1.3H6.6a1.5 1.5 0 0 1-1.5-1.3L3.5 10ZM7.5 10l3-6M16.5 10l-3-6M9 14v3M12 14v3M15 14v3',
 tag:'M3.5 12.2V4.5a1 1 0 0 1 1-1h7.7l8.3 8.3a1.5 1.5 0 0 1 0 2.1l-6.6 6.6a1.5 1.5 0 0 1-2.1 0L3.5 12.2ZM8 8h.01',
 chart:'M3 3v18h18M8 17v-5M13 17V8M18 17v-9',
 clipboard:'M9 2h6a1 1 0 0 1 1 1v2a1 1 0 0 1-1 1H9a1 1 0 0 1-1-1V3a1 1 0 0 1 1-1ZM16 4h2a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2h2M9 12h6M9 16h4',
 alarm:'M12 21a8 8 0 1 0 0-16 8 8 0 0 0 0 16ZM12 9v4l2 2M5 3 2 6M22 6l-3-3',
 scale:'M12 3v18M7 21h10M5 7h14M5 7l-3 7a3 3 0 0 0 6 0ZM19 7l-3 7a3 3 0 0 0 6 0Z',
 camera:'M14.5 4h-5L7 7H4a2 2 0 0 0-2 2v9a2 2 0 0 0 2 2h16a2 2 0 0 0 2-2V9a2 2 0 0 0-2-2h-3ZM12 16a3 3 0 1 0 0-6 3 3 0 0 0 0 6Z',
 receipt:'M4 2v20l2-1 2 1 2-1 2 1 2-1 2 1 2-1 2 1V2l-2 1-2-1-2 1-2-1-2 1-2-1-2 1ZM8 8h8M8 12h8M8 16h5',
 gear:'M12 15a3 3 0 1 0 0-6 3 3 0 0 0 0 6ZM19.4 15a1.7 1.7 0 0 0 .3 1.8l.1.1a2 2 0 1 1-2.8 2.8l-.1-.1a1.7 1.7 0 0 0-1.8-.3 1.7 1.7 0 0 0-1 1.5V21a2 2 0 1 1-4 0v-.1a1.7 1.7 0 0 0-1.1-1.5 1.7 1.7 0 0 0-1.8.3l-.1.1a2 2 0 1 1-2.8-2.8l.1-.1a1.7 1.7 0 0 0 .3-1.8 1.7 1.7 0 0 0-1.5-1H3a2 2 0 1 1 0-4h.1a1.7 1.7 0 0 0 1.5-1.1 1.7 1.7 0 0 0-.3-1.8l-.1-.1a2 2 0 1 1 2.8-2.8l.1.1a1.7 1.7 0 0 0 1.8.3H9a1.7 1.7 0 0 0 1-1.5V3a2 2 0 1 1 4 0v.1a1.7 1.7 0 0 0 1 1.5 1.7 1.7 0 0 0 1.8-.3l.1-.1a2 2 0 1 1 2.8 2.8l-.1.1a1.7 1.7 0 0 0-.3 1.8V9a1.7 1.7 0 0 0 1.5 1H21a2 2 0 1 1 0 4h-.1a1.7 1.7 0 0 0-1.5 1Z',
 scissors:'M6 9a3 3 0 1 0 0-6 3 3 0 0 0 0 6ZM6 21a3 3 0 1 0 0-6 3 3 0 0 0 0 6ZM20 4 8.1 15.9M14.5 14.5 20 20M8.1 8.1 12 12',
 bowl:'M3 11h18a9 9 0 0 1-18 0ZM8 21h8M12 3c0 2 2 2 2 4M9 4c0 2 2 2 2 4',
 drop:'M12 2.7 6.3 8.4a8 8 0 1 0 11.4 0Z',
 stool:'M5 20h14a2 2 0 0 0 0-4H5a2 2 0 0 0 0 4ZM7 16a2 2 0 0 1 0-4h10a2 2 0 0 1 0 4M9 12a2 2 0 0 1 0-4h5a2.5 2.5 0 0 0 0-5',/* C200-063: 💩 had shared 喝水's drop */
 warn:'M10.3 3.9 1.8 18a2 2 0 0 0 1.7 3h17a2 2 0 0 0 1.7-3L13.7 3.9a2 2 0 0 0-3.4 0ZM12 9v4M12 17h.01',
 bag:'M5 7h14a2 2 0 0 1 2 2v10a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V9a2 2 0 0 1 2-2ZM8 7V5a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2M8 11v6M16 11v6',
 calendar:'M5 4h14a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2ZM16 2v4M8 2v4M3 10h18',
 steth:'M5 3v6a5 5 0 0 0 10 0V3M10 14v1a5 5 0 0 0 10 0v-2M20 13a2 2 0 1 0 0-4 2 2 0 0 0 0 4Z',
 paw:'M7 10a2 2 0 1 0 0-4 2 2 0 0 0 0 4ZM11 6a2 2 0 1 0 0-4 2 2 0 0 0 0 4ZM15 6a2 2 0 1 0 0-4 2 2 0 0 0 0 4ZM19 10a2 2 0 1 0 0-4 2 2 0 0 0 0 4ZM12 11c-3 0-6 4-6 7a2.5 2.5 0 0 0 2.5 2.5c1.2 0 2.2-.8 3.5-.8s2.3.8 3.5.8A2.5 2.5 0 0 0 18 18c0-3-3-7-6-7Z',
 syringe:'M18 2l4 4M17 7l3-3M19 9 8.7 19.3a1 1 0 0 1-1.4 0l-2.6-2.6a1 1 0 0 1 0-1.4L15 5M9 11l4 4M5 19l-3 3M14 4l6 6',
 clock:'M12 21a9 9 0 1 0 0-18 9 9 0 0 0 0 18ZM12 7v5l3 2',
 folder:'M4 20h16a2 2 0 0 0 2-2V8a2 2 0 0 0-2-2h-7.9a2 2 0 0 1-1.7-.9l-.8-1.2A2 2 0 0 0 7.9 3H4a2 2 0 0 0-2 2v13a2 2 0 0 0 2 2Z',
 lungs:'M12 4v8M12 12c-1.5 0-2.5-2-4.5-2C5 10 4 13 4 16c0 2.2 1.3 4 3.5 4 2.8 0 4.5-2.2 4.5-5M12 12c1.5 0 2.5-2 4.5-2 2.5 0 3.5 3 3.5 6 0 2.2-1.3 4-3.5 4-2.8 0-4.5-2.2-4.5-5',
 book:'M2 4h6a4 4 0 0 1 4 4v13a3 3 0 0 0-3-3H2ZM22 4h-6a4 4 0 0 0-4 4v13a3 3 0 0 1 3-3h7Z',
 yarn:'M12 20.5a8.5 8.5 0 1 0 0-17 8.5 8.5 0 0 0 0 17ZM5.3 6.9c2.9 2.3 2.9 7.9 0 10.2M18.7 6.9c-2.9 2.3-2.9 7.9 0 10.2',
 help:'M12 21a9 9 0 1 0 0-18 9 9 0 0 0 0 18ZM9.1 9a3 3 0 0 1 5.8 1c0 2-3 3-3 3M12 17h.01',
 cart:'M8 22a1 1 0 1 0 0-2 1 1 0 0 0 0 2ZM19 22a1 1 0 1 0 0-2 1 1 0 0 0 0 2ZM2 2h3l2.7 13.4a2 2 0 0 0 2 1.6h9.7a2 2 0 0 0 2-1.6L23 6H6',
 tube:'M9 2v17a3 3 0 0 0 6 0V2M8 2h8M9 12h6',
 flower:'M12 15a3 3 0 1 0 0-6 3 3 0 0 0 0 6ZM12 9V6a3 3 0 1 0-3 3h3M12 9V6a3 3 0 1 1 3 3h-3M12 15v3a3 3 0 1 1-3-3h3M12 15v3a3 3 0 1 0 3-3h-3',
 phone:'M22 16.9v3a2 2 0 0 1-2.2 2 19.8 19.8 0 0 1-8.6-3.1 19.5 19.5 0 0 1-6-6A19.8 19.8 0 0 1 2.1 4.2 2 2 0 0 1 4.1 2h3a2 2 0 0 1 2 1.7c.1.9.4 1.8.7 2.7a2 2 0 0 1-.5 2.1L8 9.8a16 16 0 0 0 6 6l1.3-1.3a2 2 0 0 1 2.1-.4c.9.3 1.8.6 2.7.7a2 2 0 0 1 1.7 2Z',
 ruler:'M21.3 8.7 8.7 21.3a1 1 0 0 1-1.4 0l-4.6-4.6a1 1 0 0 1 0-1.4L15.3 2.7a1 1 0 0 1 1.4 0l4.6 4.6a1 1 0 0 1 0 1.4ZM7.5 10.5l2 2M10.5 7.5l2 2M13.5 4.5l2 2M4.5 13.5l2 2',
 heart:'M19 14c1.5-1.5 3-3.2 3-5.5A5.5 5.5 0 0 0 16.5 3c-1.8 0-3 .5-4.5 2-1.5-1.5-2.7-2-4.5-2A5.5 5.5 0 0 0 2 8.5c0 2.3 1.5 4 3 5.5l7 7Z',
 note:'M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8ZM14 2v6h6M8 13h8M8 17h5',
 medal:'M12 21a6 6 0 1 0 0-12 6 6 0 0 0 0 12ZM8.2 9.8 6 2h4l2 4 2-4h4l-2.2 7.8',
 target:'M12 21a9 9 0 1 0 0-18 9 9 0 0 0 0 18ZM12 17a5 5 0 1 0 0-10 5 5 0 0 0 0 10ZM12 13a1 1 0 1 0 0-2 1 1 0 0 0 0 2Z',
 buoy:'M12 21a9 9 0 1 0 0-18 9 9 0 0 0 0 18ZM12 16a4 4 0 1 0 0-8 4 4 0 0 0 0 8ZM5.6 5.6l3.6 3.6M14.8 14.8l3.6 3.6M14.8 9.2l3.6-3.6M5.6 18.4l3.6-3.6',
 balloon:'M12 2a6 6 0 0 1 6 6c0 4-3 7-6 8-3-1-6-4-6-8a6 6 0 0 1 6-6ZM12 16l-1 2h2l-1-2v6',
 sort:'M7 4v16M3 8l4-4 4 4M17 20V4M13 16l4 4 4-4',
 mic:'M12 2a3 3 0 0 1 3 3v6a3 3 0 0 1-6 0V5a3 3 0 0 1 3-3ZM5 10a7 7 0 0 0 14 0M12 17v5',
 toolbox:'M4 7h16a2 2 0 0 1 2 2v9a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2V9a2 2 0 0 1 2-2ZM8 7V5a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2M2 13h20M10 12v2M14 12v2',
 calc:'M6 2h12a2 2 0 0 1 2 2v16a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2ZM8 6h8M8 11h.01M12 11h.01M16 11h.01M8 15h.01M12 15h.01M16 15h.01M8 19h8',
 repeat:'M17 2l4 4-4 4M3 11V9a3 3 0 0 1 3-3h15M7 22l-4-4 4-4M21 13v2a3 3 0 0 1-3 3H3',
 search:'M11 18a7 7 0 1 0 0-14 7 7 0 0 0 0 14ZM21 21l-4.3-4.3',
 gift:'M3 8h18v4H3ZM12 8v13M19 12v9H5v-9M7.5 8a2.5 2.5 0 0 1 0-5C11 3 12 8 12 8s1-5 4.5-5a2.5 2.5 0 0 1 0 5',
 bolt:'M13 2 3 14h9l-1 8 10-12h-9Z',
 tree:'M12 22v-7M7 15h10a4 4 0 0 0 1-7.9A5 5 0 0 0 8.1 6 4 4 0 0 0 7 15Z',
 dice:'M6 3h12a3 3 0 0 1 3 3v12a3 3 0 0 1-3 3H6a3 3 0 0 1-3-3V6a3 3 0 0 1 3-3ZM8 8h.01M16 16h.01M12 12h.01M16 8h.01M8 16h.01',
 backpack:'M5 10a4 4 0 0 1 4-4h6a4 4 0 0 1 4 4v10a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2ZM9 6V4a3 3 0 0 1 6 0v2M8 14h8M8 18h8',
 cake:'M4 21v-9a2 2 0 0 1 2-2h12a2 2 0 0 1 2 2v9M2 21h20M4 15c2 1.5 4 1.5 6 0s4-1.5 6 0 4 1.5 4 0M12 10V6M12 3v.01',
 home:'M3 10 12 3l9 7v10a1 1 0 0 1-1 1h-5v-6H9v6H4a1 1 0 0 1-1-1Z',
 cap:'M22 10 12 5 2 10l10 5ZM6 12v5c3 2 9 2 12 0v-5',
 flame:'M12 22a7 7 0 0 0 7-7c0-4-3-6-4-10-2 2-3 4-3 6-1-1-2-2-2-4-3 3-5 5-5 8a7 7 0 0 0 7 7Z',
 fork:'M3 2v7a2 2 0 0 0 2 2h2a2 2 0 0 0 2-2V2M6 11v11M18 22V2c-2 1-3 4-3 7s1 4 3 4',
 pill:'M10.5 20.5a5 5 0 0 1-7-7l10-10a5 5 0 0 1 7 7ZM8.5 8.5l7 7',
 shield:'M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10Z',
 share:'M12 15V3M7 8l5-5 5 5M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4',
 pin:'M12 22s-7-6-7-12a7 7 0 0 1 14 0c0 6-7 12-7 12ZM12 12.5a2.5 2.5 0 1 0 0-5 2.5 2.5 0 0 0 0 5Z',
 image:'M5 3h14a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2ZM9 11a2 2 0 1 0 0-4 2 2 0 0 0 0 4ZM21 15l-5-5L5 21',
 save:'M5 3h11l5 5v11a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2ZM7 3v5h8M7 21v-7h10v7',
 sparkle:'M12 3l1.9 5.8L20 11l-6.1 2.2L12 19l-1.9-5.8L4 11l6.1-2.2Z',
 moon:'M21 12.8A9 9 0 1 1 11.2 3a7 7 0 0 0 9.8 9.8Z',
 sun:'M12 17a5 5 0 1 0 0-10 5 5 0 0 0 0 10ZM12 1v2M12 21v2M4.2 4.2l1.4 1.4M18.4 18.4l1.4 1.4M1 12h2M21 12h2M4.2 19.8l1.4-1.4M18.4 5.6l1.4-1.4',
 megaphone:'M3 11v2a1 1 0 0 0 1 1h3l6 5V5L7 10H4a1 1 0 0 0-1 1ZM17 9a3 3 0 0 1 0 6M20 6a7 7 0 0 1 0 12',
 id:'M4 5h16a2 2 0 0 1 2 2v10a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2V7a2 2 0 0 1 2-2ZM8 13a2 2 0 1 0 0-4 2 2 0 0 0 0 4ZM14 10h4M14 14h4M5 16c.5-1.2 1.6-2 3-2s2.5.8 3 2',
 run:'M13 4a1.5 1.5 0 1 0 0-3 1.5 1.5 0 0 0 0 3ZM6 22l3-6 3 2v4M7 12l3-4 4 1 2 4 3 1M10 8l-1 5',
 car:'M5 17h14v-5l-2-5H7l-2 5ZM5 17v2M19 17v2M7 14h.01M17 14h.01',
 compass:'M12 21a9 9 0 1 0 0-18 9 9 0 0 0 0 18ZM16 8l-2 6-6 2 2-6Z',
 map:'M9 3 3 6v15l6-3 6 3 6-3V3l-6 3ZM9 3v15M15 6v15',
 square:'M6 4h12a2 2 0 0 1 2 2v12a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2Z',
 back:'M9 14 4 9l5-5M4 9h10a6 6 0 0 1 0 12h-3',
 play:'M7 4v16l13-8Z',
 hospital:'M4 21V7a2 2 0 0 1 2-2h12a2 2 0 0 1 2 2v14M2 21h20M12 8v6M9 11h6M10 21v-3h4v3',
 bath:'M4 12h16v3a5 5 0 0 1-5 5H9a5 5 0 0 1-5-5ZM6 12V5a2 2 0 0 1 4 0M7 20l-1 2M17 20l1 2',
 smile:'M12 21a9 9 0 1 0 0-18 9 9 0 0 0 0 18ZM8 14s1.5 2 4 2 4-2 4-2M9 9h.01M15 9h.01',
 device:'M7 2h10a2 2 0 0 1 2 2v16a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2ZM11 18h2',
 cloud:'M17.5 19H8a6 6 0 1 1 5.7-7.9A4.5 4.5 0 1 1 17.5 19Z',
 tooth:'M7 3c-2 0-4 2-4 5 0 4 2 5 2 9 0 2 1 4 2.5 4S9 19 9.5 16c.3-1.5 1-2 2.5-2s2.2.5 2.5 2c.5 3 1 5 2.5 5S19 19 19 17c0-4 2-5 2-9 0-3-2-5-4-5-2.5 0-3 1.5-5 1.5S9.5 3 7 3Z',
 globe:'M12 21a9 9 0 1 0 0-18 9 9 0 0 0 0 18ZM3 12h18M12 3c2.4 2.6 3.6 5.6 3.6 9s-1.2 6.4-3.6 9c-2.4-2.6-3.6-5.6-3.6-9S9.6 5.6 12 3Z',
 palette:'M12 3a9 9 0 0 0 0 18c1 0 1.7-.8 1.7-1.7 0-.5-.2-.9-.5-1.2-.3-.3-.5-.7-.5-1.2 0-.9.8-1.7 1.7-1.7H16a5 5 0 0 0 5-5c0-4-4-7.2-9-7.2ZM7.5 12.5h.01M9.5 8h.01M14.5 8h.01M17 11.5h.01',
 access:'M12 6a1.6 1.6 0 1 0 0-3.2A1.6 1.6 0 0 0 12 6ZM5 8.6l7 1.6 7-1.6M12 10.2v4.6M12 14.8l-3 6.2M12 14.8l3 6.2',
 broom:'M14 3l-4.5 9M6.5 12h7l2.5 9H4l2.5-9ZM9 16.5l-.5 4.5M12.5 16.5l.5 4.5',
 trash:'M4 7h16M10 11v6M14 11v6M6 7l1 13a1 1 0 0 0 1 1h8a1 1 0 0 0 1-1l1-13M9 7V4h6v3',
 offline:'M2 8.8a15 15 0 0 1 4.2-2.7M10.6 5.1A15 15 0 0 1 22 8.8M5 12.6a10 10 0 0 1 3.4-2.2M15 10.6a10 10 0 0 1 4 2M8.6 16.2a5 5 0 0 1 6.5-.3M12 20h.01M3 3l18 18'};
const PD_EMOJI={'🥰':'smile','🎾':'yarn','😴':'moon','💛':'heart','💚':'coin','🧺':'basket','🛡️':'shield','🛡':'shield','🏷️':'tag','🏷':'tag','✏️':'edit','✏':'edit','✎':'edit','📊':'chart','📈':'chart','📋':'clipboard','⏰':'alarm','⚖️':'scale','⚖':'scale','📷':'camera','📸':'camera','🧾':'receipt','⚙️':'gear','⚙':'gear','✂️':'scissors','✂':'scissors','🥣':'bowl','💧':'drop','⚠️':'warn','⚠':'warn','🧳':'bag','📅':'calendar','📆':'calendar','🗓':'calendar','🗓️':'calendar','🩺':'steth','🐾':'paw','💉':'syringe','🕒':'clock','⏲️':'clock','⏱':'clock','⏱️':'clock','⏲':'clock','🗂️':'folder','🗂':'folder','📁':'folder','🫁':'lungs','📖':'book','📔':'book','🧶':'yarn','❓':'help','🛒':'cart','🧪':'tube','🔬':'tube','🌸':'flower','☎️':'phone','☎':'phone','📞':'phone','📏':'ruler','💗':'heart','❤️':'heart','🗒️':'note','🗒':'note','📝':'note','📄':'note','📜':'note','🏅':'medal','🎯':'target','🆘':'buoy','🎈':'balloon','↕️':'sort','↕':'sort','🎙️':'mic','🎙':'mic','🧰':'toolbox','🧮':'calc','🔁':'repeat','🔎':'search','🔍':'search','🎁':'gift','⚡':'bolt','🌳':'tree','🎲':'dice','🎒':'backpack','🎂':'cake','🏡':'home','🏠':'home','🎓':'cap','🔥':'flame','🍽️':'fork','🍽':'fork','💊':'pill','🛡️':'shield','🛡':'shield','📤':'share','📌':'pin','📍':'pin','🖼️':'image','🖼':'image','💾':'save','✨':'sparkle','🌙':'moon','☀️':'sun','📣':'megaphone','🪪':'id','🏃':'run','🚗':'car','🧭':'compass','🗺️':'map','🗺':'map','↩':'back','↩️':'back','▶':'play','▶️':'play','🏥':'hospital','🛁':'bath','🦷':'tooth','💩':'stool','🥫':'bowl','🍪':'cake','🌿':'flower','🐱':'paw','🐶':'paw','🍖':'bowl','🦴':'bowl','🥩':'bowl','⌕':'search','😊':'smile','📱':'device','☁️':'cloud','☁':'cloud','🌐':'globe','🎨':'palette','♿':'access','♿️':'access','🧹':'broom','🗑️':'trash','🗑':'trash','📴':'offline','📲':'device'};
const PD_EMO_RE=/^(\s*)((?:\p{Extended_Pictographic}|[↕↩▶⌕])️?(?:‍\p{Extended_Pictographic}️?)*)/u;
const PD_SCOPE='label:has(>input[name=category])>span,button,[role=button],summary,h2,h3,h4,legend,.cl-ic,.panel-title,.cl-panel-title,.mini-link,.dose-title,.section-title,.task-more,.entry-title';
function pdMask(name){return 'url("data:image/svg+xml,'+encodeURIComponent('<svg xmlns="http:'+'//www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#000" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><path d="'+PD_IC[name]+'"/></svg>')+'")'}
/* Owner 11/24 (2nd): "line icons made it dull". Tool tiles get a soft tinted badge per meaning, so a page reads by colour
   at a glance without going back to rainbow emoji: health rose, money/food amber, time sky, memories lavender, care sage,
   emergency red. Tints are mixed into the theme's own paper colour, so they follow light/dark and every palette. */
const PD_TONE=(()=>{const g={rose:'steth pill syringe heart hospital tooth lungs tube',amber:'receipt bag cart calc bowl gift medal fork target',
 sky:'calendar clock alarm repeat chart sort search folder id device cloud globe offline',lav:'book camera image note mic sparkle moon smile cake balloon flower share palette',
 red:'warn buoy megaphone shield phone'},o={};for(const [k,v] of Object.entries(g))for(const n of v.split(' '))o[n]=k;return o})();
function pdTile(el){return el.matches?.('.cl-tile,.pd-tile')||!!el.closest?.('.pd-grid,.cl-tiles,[data-r17-home],.mc-shortcuts')}
function pdChip(ic,host){if(!host||!pdTile(host)||ic.parentElement.classList.contains('pd-chip'))return;
 const c=document.createElement('span');c.className='pd-chip';c.dataset.tone=PD_TONE[ic.dataset.ic]||'sage';c.setAttribute('aria-hidden','true');ic.before(c);c.append(ic)}
/* Owner 11/24 (3rd, item 9): expense categories and moods use the same line icons, each in a small tinted badge.
   Moods get their own colours (happy amber, calm sage, playful sky, tired lavender, other rose). */
const PD_MOOD_TONE={smile:'amber',flower:'sage',yarn:'sky',moon:'lav',heart:'rose'};
function pdToneFor(ic,name){return ic.closest?.('[data-b19-pick=mood],[data-b19-mood]')&&PD_MOOD_TONE[name]||PD_TONE[name]||'sage'}
function pdChipSm(ic){if(ic.parentElement.classList.contains('pd-chip'))return;const c=document.createElement('span');c.className='pd-chip pd-chip-sm';c.dataset.tone=pdToneFor(ic,ic.dataset.ic);c.setAttribute('aria-hidden','true');ic.before(c);c.append(ic)}
function pdIconize(root){
 for(const el of root.querySelectorAll(PD_SCOPE)){
  if(el.closest('#toast,.pd-ic,[contenteditable],textarea,select,option'))continue;
  const whole=(el.textContent||'').trim();
  if(el.matches('button,[role=button]')&&PD_EMOJI[whole]==='edit'&&!el.classList.contains('pd-edit')){el.classList.add('pd-edit');if(!el.getAttribute('aria-label')&&!el.title)el.setAttribute('aria-label',uiCopy('編輯','Edit'));continue}
  const w=document.createTreeWalker(el,NodeFilter.SHOW_TEXT);let n;
  while((n=w.nextNode())){if(!n.data.trim())continue;if(n.parentElement.closest('.pd-ic,.cl-sr'))break;
   const m=n.data.match(PD_EMO_RE),name=m&&PD_EMOJI[m[2]];
   if(name){const r=document.createRange();r.setStart(n,m[1].length);r.setEnd(n,m[1].length+m[2].length);const s=document.createElement('span');s.className='pd-ic';s.dataset.ic=name;s.setAttribute('aria-hidden','true');r.surroundContents(s);
    /* a second icon right after the first (💩💧) is one picture: keep the first only, the rest is dropped from view */
    let t=s.nextSibling;while(t&&t.nodeType===3){const k=t.data.match(/^((?:\p{Extended_Pictographic}\uFE0F?)+)/u);if(!k)break;const h=document.createElement('span');h.className='pd-ic-extra';h.setAttribute('aria-hidden','true');const r2=document.createRange();r2.setStart(t,0);r2.setEnd(t,k[1].length);r2.surroundContents(h);t=h.nextSibling}}
   break}}
 /* icon badges: an element that holds nothing but one interface emoji (list markers, tile icons) */
 for(const el of root.querySelectorAll('#screen *,.modal *')){if(el.childElementCount||el.closest('#toast,.pd-ic,button.pd-edit,textarea,select,option')||el.matches('.pd-ic,.pd-ic-extra'))continue;
  const t=(el.textContent||'').trim(),name=PD_EMOJI[t];if(!name)continue;
  if(el.matches('button,[role=button]')){if(name==='edit'&&!el.classList.contains('pd-edit')){el.classList.add('pd-edit');if(!el.getAttribute('aria-label')&&!el.title)el.setAttribute('aria-label',uiCopy('編輯','Edit'))}continue}
  const s=document.createElement('span');s.className='pd-ic pd-ic-solo';s.dataset.ic=name;s.setAttribute('aria-hidden','true');s.textContent=el.textContent;el.textContent='';el.append(s);if(el.matches('.entry-emoji'))el.dataset.tone=pdToneFor(el,name)}
 /* tinted badges for tile icons, after the emoji extras are tucked away */
 for(const ic of root.querySelectorAll('.pd-ic:not(.pd-chip>.pd-ic)')){const host=ic.closest('button,[role=button]');if(host&&pdTile(host))pdChip(ic,host);else if(ic.closest('[data-b19-pick=mood],label:has(>input[name=category])'))pdChipSm(ic)}}
(function(){if(document.getElementById('pd-polish'))return;const s=document.createElement('style');s.id='pd-polish';
 s.textContent=Object.keys(PD_IC).map(k=>'.pd-ic[data-ic='+k+']{-webkit-mask-image:'+pdMask(k)+';mask-image:'+pdMask(k)+'}').join('')+
  '.pd-ic{display:inline-block;width:1.15em;height:1.15em;vertical-align:-.2em;margin-inline-end:.3em;background:currentColor;-webkit-mask-repeat:no-repeat;mask-repeat:no-repeat;-webkit-mask-position:center;mask-position:center;-webkit-mask-size:contain;mask-size:contain;overflow:hidden;text-indent:2em;white-space:nowrap;color:inherit;flex-shrink:0}'+
  '.pd-ic-extra{position:absolute;width:1px;height:1px;overflow:hidden;clip-path:inset(50%);white-space:nowrap}.pd-ic-solo{margin:0;width:1.1em;height:1.1em;color:var(--green)}'+'.cl-ic>.pd-ic,.cl-ic.pd-ic{width:22px;height:22px;margin:0 auto}.cl-tile .cl-ic{color:var(--green)}'+
  ':root:root:root .pd-edit{font-size:0!important;width:44px;min-width:44px;height:44px;min-height:44px;padding:0!important;display:inline-grid;place-items:center;border-radius:50%!important;background:var(--paper)!important;color:var(--green)!important;border:1px solid var(--btn-edge,var(--green))!important;box-shadow:none!important;flex-shrink:0}'+
  /* owner 11/24: every edit pencil sits dead centre. The emoji kept for screen readers and tests leaves the grid flow,
     so it no longer takes a second row that pushed the pencil up */
  ':root:root:root .pd-edit{position:relative!important;place-items:center!important;place-content:center!important}'+
  ':root:root .pd-edit>*{position:absolute!important;top:50%;left:50%;width:1px!important;height:1px!important;margin:0!important;padding:0!important;overflow:hidden!important;clip-path:inset(50%)!important}'+
  '.pd-edit::before{grid-area:1/1;margin:0!important;content:"";width:18px;height:18px;background:currentColor;-webkit-mask:'+pdMask('edit')+' center/contain no-repeat;mask:'+pdMask('edit')+' center/contain no-repeat}'+
  /* one thin ring for the sheet close, no inner double ring */
  ':root:root .modal .close{box-shadow:none!important;background:transparent!important;font-size:18px;font-weight:400;line-height:1}'+
  /* required marker: quiet text, not a red pill */
  ':root:root label[data-b20-req]::after{border:0!important;padding:0!important;margin-left:6px;font-size:12px;font-weight:600;color:var(--muted)!important;letter-spacing:.02em;vertical-align:0}'+
  /* tinted icon badges (tiles only) */
  '.pd-chip{--tone:#4f8a63;display:inline-grid;place-items:center;width:40px;height:40px;border-radius:13px;flex-shrink:0;background:color-mix(in srgb,var(--tone) 15%,var(--paper,#fffdf8));color:color-mix(in srgb,var(--tone) 82%,var(--ink,#1f2a22));margin:0 auto 6px;transition:transform .15s}'+
  '.pd-chip[data-tone=rose]{--tone:#c2566b}.pd-chip[data-tone=amber]{--tone:#c4862a}.pd-chip[data-tone=sky]{--tone:#3f7cb8}.pd-chip[data-tone=lav]{--tone:#7d6bb3}.pd-chip[data-tone=red]{--tone:#c0392b}'+
  '.pd-chip>.pd-ic{margin:0!important;width:21px!important;height:21px!important;vertical-align:0}'+
  ':is(.cl-tile,.pd-tile):active .pd-chip{transform:scale(.92)}'+
  ':root:root:root button:has(.pd-chip:not(.pd-chip-sm)),:root:root:root [role=button]:has(.pd-chip:not(.pd-chip-sm)){min-height:88px;display:flex!important;flex-direction:column;align-items:center;justify-content:center;gap:6px;line-height:1.3!important;padding-block:12px!important;height:auto!important}'+
  ':root:root :is(button,[role=button]) .pd-chip{margin:0}'+
  ':is(.cl-ic,.mc-ic):has(>.pd-chip){display:contents!important}'+
  /* small tinted badges inside choice chips and history rows */
  ':root:root .pd-chip.pd-chip-sm{width:26px;height:26px;border-radius:9px;margin:0 6px 0 0;vertical-align:middle;display:inline-grid}'+
  '.pd-chip-sm>.pd-ic{width:16px!important;height:16px!important}'+
  ':root:root .batch-chips span.pd-chip.pd-chip-sm{min-height:0;padding:0;border:0;border-radius:9px;background:color-mix(in srgb,var(--tone) 15%,var(--paper,#fffdf8));font-size:inherit}'+
  ':root:root .batch-chips span.pd-ic{min-height:0;padding:0;border:0;border-radius:0;background:currentColor;display:inline-block}'+
  '.entry-emoji[data-tone]{--tone:#4f8a63;background:color-mix(in srgb,var(--tone) 15%,var(--paper,#fffdf8))!important;color:color-mix(in srgb,var(--tone) 82%,var(--ink,#1f2a22))!important;display:grid!important;place-items:center}'+
  '.entry-emoji[data-tone] .pd-ic-solo{color:inherit;width:20px;height:20px}'+
  '.entry-emoji[data-tone=rose]{--tone:#c2566b}.entry-emoji[data-tone=amber]{--tone:#c4862a}.entry-emoji[data-tone=sky]{--tone:#3f7cb8}.entry-emoji[data-tone=lav]{--tone:#7d6bb3}.entry-emoji[data-tone=red]{--tone:#c0392b}'+
  /* emergency / lost: a warm red that reads as "important", never as decoration */
  ':root:root:root [data-action=emergencySheet]{color:var(--danger,#b3261e)!important;border-color:color-mix(in srgb,var(--danger,#b3261e) 70%,var(--paper,#fff))!important;background:color-mix(in srgb,var(--danger,#b3261e) 7%,var(--paper,#fff))!important;font-weight:700}'+
  /* hero photo: the camera badge sits on the ring at 45°, a clean small circle outside the face */
  ':root .hero .avatar-edit{right:calc(14.6% - 3.5px - 16px)!important;bottom:calc(14.6% - 3.5px - 16px)!important;width:32px;height:32px;box-shadow:0 0 0 3px var(--paper,#fffdf8),0 2px 6px #10251f26;border:0}'+
  /* 最近： quick fills — two even columns, label on its own line, odd last one spans the row */
  '.recent-chips.recent-chips{display:grid!important;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px;align-items:stretch;justify-items:stretch}'+
  '.recent-chips .recent-label{grid-column:1/-1;text-align:start;justify-self:start;opacity:1;color:var(--muted);font-size:.8rem;font-weight:600}'+
  '.recent-chips.recent-chips .insight-chip{width:100%;max-width:none;margin:0;text-align:center}'+
  '.recent-chips>.insight-chip:last-child:nth-child(even){grid-column:1/-1}'+
  /* history rows: amount/duration and the edit circle sit side by side, centred on the row */
  ':root .entry>.entry-end{display:flex;flex-direction:row;align-items:center;justify-content:flex-end;gap:10px;flex-shrink:0;text-align:end}'+
  ':root .entry>.entry-end>:not(button){white-space:nowrap;font-variant-numeric:tabular-nums}'+
  '@media (max-width:359px){:root .entry>.entry-end{flex-direction:column;align-items:flex-end;gap:8px}}'+
  /* one back-to-top button: the older green one steps aside when the settings one is on, and matches it otherwise */
  'html[data-r29-totop] .b19-top{display:none!important}'+
  ':root .b19-top.b19-top{left:auto;right:14px;width:44px;height:44px;background:var(--paper,#fff);color:var(--ink,#1f2a22);border:1px solid color-mix(in srgb,var(--ink,#1f2a22) 60%,var(--paper,#fff));box-shadow:0 4px 12px #10251f26;font-size:1.1rem}'+
  /* diet batch: helpers sit at the top as one calm strip */
  '.batch-helpers{display:grid;gap:8px;margin:4px 0 12px;padding:10px 12px;border-radius:14px;background:color-mix(in srgb,var(--green,#416b54) 6%,var(--paper,#fff))}'+
  '.batch-helpers>.button{min-height:44px;width:100%}.batch-helpers .batch-detail-links{margin:0;display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px;align-items:center;font-size:.8rem;color:var(--muted)}'+
  ':root:root:root .batch-helpers .batch-detail-links>button{width:100%;min-height:44px;margin:0}.batch-helpers .batch-detail-links>button:last-child:nth-child(odd){grid-column:1/-1}';
 document.head.append(s)})();
{let pdQueued=false;const run=()=>{pdQueued=false;try{pdIconize(document.body)}catch(e){/* decorative only; never block the app */}};
 new MutationObserver(()=>{if(!pdQueued){pdQueued=true;queueMicrotask(run)}}).observe(document.body,{childList:true,subtree:true,characterData:true});run()}
/* Layout merges (owner 11/24: merge what belongs together). Buttons that sat as separate lone blocks are gathered into one
   tile panel. Their original containers move intact (other features and tests still find them) and lay their buttons into
   the panel grid with display:contents. Rows are always equal-width and full: 5 tiles = 3 + 2, 4 = 2 + 2. */
function pdRows(n){return n<=3?[n]:n===4?[2,2]:n%3===0?Array(n/3).fill(3):n%3===1?[...Array((n-4)/3).fill(3),2,2]:[...Array((n-2)/3).fill(3),2]}
function pdGroup(screen,key,title,nodes){
 if(screen.querySelector('[data-pd-group="'+key+'"]'))return;nodes=nodes.filter(Boolean);if(nodes.length<2)return;
 const btns=nodes.flatMap(n=>[...n.querySelectorAll('button')].filter(b=>!b.hidden));if(btns.length<2)return;
 const g=document.createElement('div');g.className='cl-panel pd-group';g.dataset.pdGroup=key;g.setAttribute('role','group');g.setAttribute('aria-label',title);
 const t=document.createElement('div');t.className='cl-panel-title';t.textContent=title;const grid=document.createElement('div');grid.className='pd-grid';
 nodes[0].before(g);g.append(t,grid);nodes.forEach(n=>{n.classList.add('pd-merged');grid.append(n)});
 let i=0;for(const per of pdRows(btns.length))for(let k=0;k<per;k++){const b=btns[i++];b.style.gridColumn='span '+(6/per);b.classList.add('pd-tile','cl-tile')}}
function pdLayout(){const s=document.querySelector('#screen');if(!s)return;
 if(meta.tab==='home'){const sum=[...s.querySelectorAll(':scope>.section-row')].find(r=>/今天的摘要|Today/.test(r.textContent));
  /* memorial mode (owner 11/24): the page itself says daily shortcuts are gone, so 近期待辦／今天做了什麼／所有毛孩 step aside
     and the care toolbox follows the profile card instead of sitting above the heading */
  if(s.querySelector(':scope>.memorial-home')){const mc=s.querySelector(':scope>[data-mc-home]'),r17=s.querySelector(':scope>[data-r17-home]'),hero=s.querySelector(':scope>.pet-overview');
   if(mc)mc.style.display='none';if(r17&&hero&&hero.nextElementSibling!==r17)hero.after(r17)}
  try{pdHomeNotes(s)}catch(e){/* layout only */}
  pdHomeTidy(s);
  /* only where the app itself shows 今天的摘要 (memorial mode hides it) */
  if(sum)pdGroup(s,'home-today',uiCopy('今天的摘要','Today'),[s.querySelector(':scope>[data-mc-home]'),s.querySelector(':scope>[data-r17-home]'),s.querySelector(':scope>.home-tools')]);
  if(s.querySelector('[data-pd-group=home-today]')&&sum)sum.style.display='none'}
 if(meta.tab==='health')pdGroup(s,'health-more',uiCopy('照護跟進','Care follow-up'),[s.querySelector(':scope>.rp-entry'),s.querySelector(':scope>.va-grid'),s.querySelector(':scope>.tc-grid')]);
 if(meta.tab==='fund')pdFundTidy(s);
 if(meta.tab==='health'){pdWeightLink(s);pdWeightOne(s)}
 if(meta.tab==='fund'){const fc=s.querySelector(':scope>.fc-entry'),head=s.querySelector(':scope>.heading');if(fc&&head&&fc.nextElementSibling===head&&!fc.dataset.pdMoved){fc.dataset.pdMoved='1';const last=s.querySelector(':scope>.rp-entry')||s.lastElementChild;last.after(fc)}
  const open=fc?.querySelector(':scope>[data-action=fcOpen]'),rp=s.querySelector(':scope>.rp-entry');
  if(open&&rp&&!s.querySelector('[data-pd-group=fund-more]')){const w=document.createElement('div');w.className='pd-fc-open';rp.after(w);w.append(open);pdGroup(s,'fund-more',uiCopy('帳本工具','Ledger tools'),[rp,w])}}
 if(meta.tab==='diary'){const add=s.querySelector(':scope>[data-action=addDiary]'),find=s.querySelector(':scope>[data-action=recordSearch]');
  if(add&&find&&add.nextElementSibling===find){const w=document.createElement('div');w.className='pd-pair';add.before(w);w.append(add,find)}}}
/* Owner 11/24 (3rd) checklist. Nothing is deleted: moved buttons keep their data-action, and the panels they leave stay
   in the page, only out of view, so every other feature still finds them.
   1 home 觀察工具 → only on the health page; 2 常用推薦 joins 快速記錄; 3 首頁排序 → settings, 毛孩的聲音 → pet profile,
   紀錄總覽 joins 今天的摘要; 6 暫時照護計畫 only on the health page. */
function pdOff(el){if(el){el.style.setProperty('display','none','important');el.dataset.pdOff=''}}
function pdHomeTidy(s){
 const tools=s.querySelector(':scope>.home-tools');
 if(tools)for(const a of ['homeLayout','voiceManage']){const b=tools.querySelector(':scope [data-action='+a+']');if(b){b.hidden=true;pdOff(b)}}
 pdOff(s.querySelector(':scope>.tc-grid'));
 const cl=s.querySelector(':scope>.daily-observations [data-cl-tools]'),sc=s.querySelector(':scope>.daily-shortcuts');
 const rec=cl?.querySelector('[data-action=recordRecommendations]');
 if(rec&&sc){const like=sc.querySelector(':scope>button');rec.className=(like?like.className:'panel panel-button')+' pd-rec';sc.append(rec)}
 if(cl&&sc)pdOff(cl)}
/* 7 legacy currency notice hides once nothing is left to review; 8 期間收支摘要／管理支出分類 and 基金小工具 become one card */
function pdFundTidy(s){
 const fc=s.querySelector(':scope>.fc-entry'),note=fc?.querySelector('[data-fc-legacy-notice]');
 if(note&&!fc.querySelector('[data-fc-legacy-bucket] [data-action=fcReview]'))note.hidden=true;
 /* drawn as one card: both panels stay where they are (their own titles step aside), the buttons share one grid */
 const fi=s.querySelector(':scope>.fi-panel[data-cl-tools]'),r18=s.querySelector(':scope>[data-r18-panel=fund]');
 if(fi&&r18&&fi.nextElementSibling===r18)pdGroup(s,'fund-tools',uiCopy('基金小工具','Fund tools'),[fi,r18])}
/* 11 調整圖表界線 becomes a small link beside the 體重趨勢 heading */
/* AI-33：只有 1 筆體重時不畫單點與刻度，改成一句引導；「查看 1 筆數值」照舊保留。 */
function pdWeightOne(s){const w=s.querySelector('.weight-trend'),svg=w?.querySelector('svg.weight-svg');if(!svg||'pdOne' in svg.dataset||svg.querySelectorAll('circle').length!==1)return;
 svg.dataset.pdOne='';svg.setAttribute('hidden','');const n=svg.previousElementSibling,t=pdT('再記 1 筆，就能看到體重的變化曲線。','Log one more weight to see the trend line.');if(n?.matches?.('p.smallprint')&&n.textContent!==t)n.textContent=t}
function pdWeightLink(s){const w=s.querySelector('.weight-trend'),b=w?.querySelector(':scope>[data-action=weightAxis]'),row=w?.querySelector(':scope>.section-row');
 if(!b||!row)return;b.className='mini-link pd-axis';const add=row.querySelector('[data-action=quickWeight]');const end=document.createElement('span');end.className='pd-row-links';row.append(end);if(add)end.append(b,add);else end.append(b)}
/* 3 the moved entries: 首頁排序 under 外觀 in 帳號與資料安全; 毛孩的聲音 at the top of this pet's profile sheet */
function pdSheets(){
 for(const m of document.querySelectorAll('.modal')){
  const ap=m.querySelector('[data-action=appearance]');
  if(ap&&!m.querySelector('[data-pd-home-layout]')){const b=document.createElement('button');b.type='button';b.className=ap.className;b.dataset.action='homeLayout';b.dataset.pdHomeLayout='';const ic=document.createElement('span');ic.className='cl-ic';ic.setAttribute('aria-hidden','true');ic.textContent='↕️';b.setAttribute('aria-label',uiCopy('首頁顯示與排序','Home items and order'));b.append(ic,uiCopy('首頁顯示與排序','Home items and order'));const r29=ap.nextElementSibling?.matches('[data-action=r29Sheet]')?ap.nextElementSibling:ap;r29.after(b)}
  if(ap)pdAcctTools(m,ap);pdHsSheet(m);pdWtools(m);
  const f=m.querySelector('form[data-form=petEdit]');
  if(f&&!m.querySelector('[data-pd-voice]')&&f.elements.petId?.value&&f.elements.petId.value===currentPet()?.id){
   const b=document.createElement('button');b.type='button';b.className='button outline wide pd-voice';b.dataset.action='voiceManage';b.dataset.pdVoice='';b.textContent='🎙️ '+uiCopy('毛孩的聲音','Pet voices');
   f.addEventListener('input',()=>{f.dataset.pdDirty='1'});f.addEventListener('change',()=>{f.dataset.pdDirty='1'});f.before(b)}
  const r=m.querySelector('form[data-form=routine]');if(r)pdCycle(r);try{pdOptMarks(m)}catch(e){/* labels only */}}}
/* #13 必填／選填一致：表單有必填欄時，沒標示的選填文字欄補「（可略過）」；基金、備份、帳號表單不在範圍內。 */
const PD_OPT_FORMS=/^(routine|health|healthEdit|diary|diaryEdit|activityManual|activityEdit|pet|petEdit|careProfile|observation|observationBatch|anniversaryReminder|dailyReminder|r17[A-Za-z]+|r18Item|r18Add|r23Log|r23Plan|r24Route|r25Log|vetQuestions|supply)$/;
function pdOptMarks(m){for(const f of m.querySelectorAll('form[data-form]')){if(!PD_OPT_FORMS.test(f.dataset.form)||!f.querySelector('[required]'))continue;
 for(const i of f.querySelectorAll('input:not([type]),input[type=text],input[type=date],input[type=time],input[type=tel],input[type=url],textarea')){
  if(i.required||i.type==='hidden'||!i.labels?.length)continue;const l=i.labels[0];if(l.querySelector('.pd-opt')||/可略過|選填|可留白|可留空|不填|optional/i.test(l.textContent))continue;
  if(i.closest('details')?.querySelector(':scope>summary')?.textContent.match(/可略過|optional/i))continue;
  const sp=document.createElement('span');sp.className='pd-opt';sp.textContent=uiCopy('（可略過）',' (optional)');l.append(sp)}}}
/* #13 錯誤訊息在欄位旁：瀏覽器擋下送出時，在出錯欄位下方顯示同一句說明（表單底部的提示仍保留）。 */
document.addEventListener('invalid',ev=>{const e=ev.target,f=e?.form;if(!f||!f.closest('.modal')||e.type==='checkbox'||e.type==='radio')return;
 setTimeout(()=>{if(!e.isConnected||e.validity.valid)return;const id=(e.id||e.name||'f')+'-pd-err';let p=f.querySelector('[data-pd-err-for="'+CSS.escape(e.name||e.id)+'"]');
  if(!p){p=document.createElement('p');p.className='pd-ferr';p.id=id;p.dataset.pdErrFor=e.name||e.id;const par=e.parentElement,cs=par&&getComputedStyle(par);
   (cs&&cs.display.includes('flex')&&!cs.flexDirection.startsWith('column')&&par!==f?par:e).after(p);
   e.setAttribute('aria-describedby',((e.getAttribute('aria-describedby')||'')+' '+id).trim())}
  p.textContent=typeof b19Reason==='function'?b19Reason(e):e.validationMessage;p.hidden=false},0)},true);
document.addEventListener('input',ev=>{const e=ev.target;if(!e?.form)return;const p=e.form.querySelector('[data-pd-err-for="'+CSS.escape(e.name||e.id||'')+'"]');if(p&&e.validity?.valid)p.hidden=true},true);
/* unsaved profile edits are never dropped by opening the voices sheet */
document.addEventListener('click',e=>{const b=e.target.closest?.('[data-pd-voice]');if(!b)return;const f=b.closest('.modal')?.querySelector('form[data-form=petEdit]');
 if(f?.dataset.pdDirty){e.preventDefault();e.stopImmediatePropagation();toast(uiCopy('請先儲存毛孩資料的修改，再開啟毛孩的聲音','Save the profile changes first, then open pet voices'),'warning')}},true);
/* 5 routine cycle: clear choices (每 1／2／4 週…) follow the chosen unit instead of −1／+1; the number field stays for anything else */
const PD_CYCLE={day:[1,2,3,7,14],week:[1,2,3,4],month:[1,2,3,6,12],year:[1,2,3]};
const PD_UNIT={day:['天','day','days'],week:['週','week','weeks'],month:['個月','month','months'],year:['年','year','years']};
function pdCycle(form){const inp=form.elements.repeat_every,unit=form.elements.repeat_unit;if(!inp||!unit||inp.type==='hidden')return;
 inp.dataset.noQuick='';const old=inp.nextElementSibling;if(old?.matches?.('[data-quick-for=repeat_every]'))old.remove();
 let box=form.querySelector('[data-pd-cycle]');const row=inp.closest('.time-row')||inp.parentElement;
 if(!box){box=document.createElement('div');box.className='insight-chips quick-chips pd-cycle';box.dataset.quickFor='repeat_every';box.dataset.pdCycle='';box.setAttribute('role','group');box.setAttribute('aria-label',uiCopy('常用週期','Common cycles'));row.after(box)}
 const u=unit.value,max=inp.max!==''?Number(inp.max):Infinity,vals=(PD_CYCLE[u]||[]).filter(n=>n<=max);
 if(box.dataset.unit!==u){box.dataset.unit=u;const w=PD_UNIT[u]||['','',''];box.replaceChildren(...vals.map(n=>{const zh='每 '+n+' '+w[0],en='Every '+n+' '+(n===1?w[1]:w[2]);return insightChip(uiCopy(zh,en),uiCopy(zh,en),'quickSet',String(n))}))}
 box.hidden=!vals.length||unit.disabled;
 for(const c of box.children){const on=c.dataset.quickSet===String(Number(inp.value));c.classList.toggle('on',on);c.setAttribute('aria-pressed',String(on))}}
for(const t of ['input','change'])document.addEventListener(t,e=>{const f=e.target?.form;if(f?.dataset.form==='routine'&&['repeat_every','repeat_unit'].includes(e.target.name))pdCycle(f)});
/* new (owner 11/24): every timeline and record list shows the latest five and folds the rest, using round 28's fold.
   Lists that already fold or page (活動歷史, 回憶時間軸, 觀察歷史, 基金流水帳) keep their own behaviour. */
{const base=r28Fold;r28Fold=function(...a){const r=base.apply(this,a);try{pdFoldAll()}catch(e){/* never block the page */}return r}}
function pdFoldAll(){const s=document.getElementById('screen');if(!s)return;
 const skip=new Set(R28_FOLDS.flatMap(([,z,e])=>[z,e]).concat(['基金流水帳','Fund ledger']));
 for(const head of s.querySelectorAll('.section-row')){if(head.closest('.observation-history'))continue;const title=(head.querySelector('h3')?.textContent||'').trim();
  if(!title||skip.has(title)||!/時間軸|歷史|紀錄|Timeline|History|Records?\b/i.test(title))continue;
  const rows=[],extra=[];let n=head.nextElementSibling,last=null;
  while(n&&!n.matches('.section-row,section,[data-r18-panel],.cl-panel,.panel')){if(n.matches('.entry')){rows.push(n);last=n}else if(n.matches('.list-more'))extra.push(n);n=n.nextElementSibling}
  if(last)r28FoldList('pd:'+meta.tab+':'+title,rows,last,extra)}}
/* Owner 11/24 (4th, iPhone): observation cards read top-down with even spacing; the time never sits alone after a
   dangling「·」. The text stays the same for screen readers and tests: the separator is only drawn smaller. */
function pdObsCards(){for(const d of document.querySelectorAll('#screen .observation-grid .observation-group .desc:not([data-pd-ob])')){
 const m=d.textContent.match(/^(.*\S)(\s*[·・]\s*)(\d{1,2}:\d{2})$/);d.dataset.pdOb='';if(!m)continue;
 const a=document.createElement('span'),dot=document.createElement('span'),t=document.createElement('span');a.className='pd-ob-s';a.textContent=m[1];dot.className='pd-ob-dot';dot.textContent=m[2];t.className='pd-ob-t';t.textContent=m[3];a.append(dot);d.replaceChildren(a,t)}
 /* narrow screens: a title breaks at its「｜」, never inside a word (補｜給) */
 for(const h of document.querySelectorAll('#screen .observation-grid .observation-group>strong:not([data-pd-ob])')){h.dataset.pdOb='';
  for(const n of [...h.childNodes]){if(n.nodeType!==3||!/｜/.test(n.data))continue;const parts=n.data.split(/(?<=｜)/);const f=document.createDocumentFragment();
   for(const x of parts){const sp=document.createElement('span');sp.className='pd-ob-w';sp.textContent=x;f.append(sp)}n.replaceWith(f)}}}
/* microtasks, not requestAnimationFrame: work lands before paint and never consumes a frame callback other code is waiting for */
{let q=false;const run=()=>{q=false;try{pdLayout()}catch(e){/* decorative only; never block the app */}try{pdSheets()}catch(e){/* decorative only */}try{pdObsCards()}catch(e){/* decorative only */}};new MutationObserver(()=>{if(!q){q=true;queueMicrotask(run)}}).observe(document.body,{childList:true,subtree:true});run()}
(function(){const s=document.getElementById('pd-polish');if(!s||s.dataset.layout)return;s.dataset.layout='1';
 s.textContent+='.pd-group .pd-grid{display:grid;grid-template-columns:repeat(6,minmax(0,1fr));gap:1px;background:var(--cl-div,var(--line));border-top:1px solid var(--cl-div,var(--line))}'+
  '.pd-group .pd-merged,.pd-group .pd-merged :is(.mc-shortcuts,.fi-panel,.cl-tools){display:contents!important}'+
  ':root:root:root .pd-group .pd-grid button.pd-tile{width:auto!important;min-width:0;margin:0!important;min-height:68px;padding:10px 6px;border:0!important;box-shadow:none!important;border-radius:0!important;background:var(--paper)!important;color:var(--green)!important;font-size:14px;font-weight:700;line-height:1.3;white-space:normal;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:4px;text-align:center}'+
  ':root:root .pd-group .pd-grid button.pd-tile:active{background:var(--btn-tint,var(--green2))!important}'+
  '.pd-group .pd-tile .pd-ic,.pd-group .pd-tile .mc-ic{margin:0;width:22px;height:22px;font-size:20px}'+
  '.pd-group .pd-merged>.cl-panel-title{display:none}'+
  /* tool tiles show the name only (owner 11/24): the short description stays for screen readers */
  ':is(.cl-tile,.pd-tile) :is(.cl-sub,.sup-tile-sub){position:absolute!important;width:1px!important;height:1px!important;overflow:hidden!important;clip-path:inset(50%)!important;white-space:nowrap!important;margin:0!important;padding:0!important}'+
  /* observation cards: content from the top, title row with the ＋ on its right, even line spacing, no ragged gaps */
  ':root:root:root .observation-grid .observation-group{display:flex;flex-direction:column;justify-content:flex-start;align-items:stretch;text-align:left;padding:14px 14px 14px 16px;min-height:0}'+
  ':root:root .observation-grid .observation-group>strong{position:relative;display:block;width:100%;padding-right:28px;line-height:1.35}'+
  ':root:root .observation-grid .observation-group .record-plus{position:absolute;right:0;top:50%;transform:translateY(-50%);margin:0;line-height:1}'+
  ':root:root .observation-grid .observation-group .desc{display:flex;flex-wrap:wrap;align-items:baseline;column-gap:.5em;margin-top:6px;line-height:1.45;font-variant-numeric:tabular-nums}'+
  '.observation-grid .pd-ob-s{min-width:0}.observation-grid .pd-ob-dot{white-space:pre;font-size:0}.observation-grid .pd-ob-t{white-space:nowrap;opacity:.85}.observation-grid .pd-ob-w{white-space:nowrap}'+
  ':root:root .observation-grid .observation-group .observation-last{margin-top:8px;line-height:1.5}'+
  '@media (max-width:359px){:root:root:root .observation-grid .observation-group{padding:12px 10px 12px 12px}:root:root .observation-grid .observation-group>strong{padding-right:20px;letter-spacing:-.01em}:root:root .observation-grid .observation-group .record-plus{font-size:18px}}'+
  '.daily-shortcuts>.pd-rec{grid-column:1/-1}'+
  '.weight-trend>.section-row .pd-row-links{display:inline-flex;align-items:center;gap:14px;margin-inline-start:auto}.pd-axis.pd-axis{font-weight:600;color:var(--muted)}'+
  '.pd-cycle{margin-top:8px}.pd-cycle .insight-chip.on{background:var(--green);color:var(--paper,#fff);border-color:var(--green)}'+
  '.modal .pd-voice{margin:4px 0 12px}'+
  '.pd-pair{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px;margin:12px 0}.pd-pair>.button{width:auto!important;margin:0!important;min-height:48px}'+
  '.pet-overview .hero :is([data-action=petProfile],[data-action=emergencySheet]){width:100%;justify-content:center}'+
  '.walk-circle+[data-action=addActivity]{margin-top:12px}'+
  '.fc-entry [data-fc-legacy-bucket]{margin:12px 0;border:1px solid var(--line);border-radius:14px;padding:12px 14px;background:var(--paper)}.fc-entry [data-fc-legacy-bucket] h3{font-size:15px;margin:0 0 2px}.fc-entry [data-fc-legacy-bucket]>p{font-size:12px;color:var(--muted);margin:0 0 6px}'+
  '.fc-entry .fc-row{display:grid;grid-template-columns:minmax(0,1fr) auto;gap:2px 10px;align-items:center;padding:10px 0;border-top:1px solid var(--line);font-size:14px}.fc-entry .fc-row>span:first-child{font-weight:700}.fc-entry .fc-row>span:nth-child(2){grid-column:1;font-size:13px;color:var(--muted)}.fc-entry .fc-row>button{grid-column:2;grid-row:1/3;width:auto!important;margin:0!important;min-height:44px;padding:0 14px}';
})();
/* Owner 11/24 (5th): 「介面排版按鈕全面更新」 — button & spacing system v2, built on v1 (docs/CLAUDE_BUTTON_SYSTEM_20261109.md):
   still four button kinds and the same palette variables, so all 20 light/dark × accent × surface looks follow. This pass puts
   size, type and rhythm on one scale, brings the last stray switches (回憶 日記／相簿／月曆, 體重 7 天／30 天／全部) onto the v1
   track, turns the account sheet's stack of framed buttons into one grouped list, and stops Chinese labels breaking one
   character onto its own line. Visual only: every button keeps its element, data-action and text. */
(function(){if(document.getElementById('pd-system'))return;const s=document.createElement('style');s.id='pd-system';
 const E='var(--btn-edge,var(--green))',T='var(--btn-tint,var(--green2))',ON='background:var(--action-bg,var(--green))!important;color:var(--action-ink,#fff)!important';
 const B=':is(.button,.mini-button):not(.cl-tile):not(.cl-row):not(.pd-tile):not(.pd-edit):not(.panel)';
 const A='.modal:has(>[data-action=retentionSettings],>[data-action=eraseGuest])',R=':is(.button.outline,.button.secondary).wide:not(.danger)';
 s.textContent=
  /* tokens: one scale for heights, corners, type and gaps (8 inside a group, 12 between groups, 16 between sections) */
  ':root{--pd-h:44px;--pd-h-cta:48px;--pd-r-btn:13px;--pd-r-chip:11px;--pd-r-seg:10px;--pd-fs-btn:14px;--pd-fs-cta:15px;--pd-gap:8px;--pd-gap-group:12px;--pd-gap-section:16px}'+
  /* buttons: same corner and type everywhere; the filled main action of a sheet is the larger, bolder one
     (sheets only: on the page two half-width buttons would wrap at 320 px) */
  ':root:root '+B+'{min-height:var(--pd-h);line-height:1.25;text-wrap:balance}'+
  ':root:root .button:not(.cl-tile):not(.cl-row):not(.pd-tile):not(.panel){border-radius:var(--pd-r-btn);font-size:var(--pd-fs-btn)}'+
  ':root:root .mini-button:not(.cl-tile):not(.pd-tile):not(.pd-edit):not(.dose-check):not(.routine-check):not(.task-state):not(.panel){border-radius:var(--pd-r-chip)}'+
  ':root:root:root .modal .button.wide:not(.outline):not(.secondary):not(.danger):not(.reminder-button):not(.cl-tile):not(.cl-row){min-height:var(--pd-h-cta);font-size:var(--pd-fs-cta);font-weight:700;letter-spacing:.02em}'+
  /* a half-width pair (回憶 ＋ 記錄今天的故事｜搜尋所有紀錄) keeps one line on a 320 px phone */
  '@media (max-width:359px){:root:root #screen .pd-pair>.button{font-size:13px;padding-inline:8px}}'+
  /* v1 track for the two switches that were still loose buttons */
  ':root:root #screen :is(.memory-nav,.weight-ranges){display:grid;grid-template-columns:none;grid-auto-flow:column;grid-auto-columns:minmax(0,1fr);flex-wrap:nowrap;gap:4px;padding:4px;border-radius:14px;background:'+T+';border:1px solid '+E+';align-items:stretch}'+
  ':root:root #screen :is(.memory-nav,.weight-ranges) button{border:0!important;box-shadow:none!important;background:transparent!important;color:var(--green)!important;border-radius:var(--pd-r-seg);min-height:var(--pd-h);width:auto;margin:0;padding:8px 6px;font-size:var(--pd-fs-btn);font-weight:700;line-height:1.25}'+
  ':root:root:root #screen :is(.memory-nav,.weight-ranges) button[aria-pressed=true]{'+ON+'}'+
  ':root:root #screen .memory-nav{margin-bottom:var(--pd-gap-section)}'+
  /* v1 rule 7: a card's top-right add action is a text link — 今日待辦's ＋ 新增照護 was the last framed one */
  ':root:root:root #screen .today-tasks>.dose-head>.mini-button[data-action=addRoutine]{border:0!important;background:none!important;box-shadow:none!important;color:var(--green);font-weight:700;text-decoration:underline;text-underline-offset:3px;padding:10px 4px;min-height:var(--pd-h)}'+
  /* page heading: 切換毛孩 never breaks into 切換毛／孩 on a 320 px phone */
  '#screen .heading>:first-child{min-width:0}#screen .heading .pet-switch{white-space:nowrap;flex:none}'+
  /* Chinese line breaks: titles and tiles split evenly, paragraphs never leave one character alone */
  ':is(#screen,.modal) :is(.cl-tile,.pd-tile,h2,h3,h4,.entry-title,.panel-title,.cl-panel-title,legend,.hero p){text-wrap:balance}'+
  ':is(#screen,.modal) :is(p,.card-note,.login-note,.smallprint,.empty,.desc,.entry-text){text-wrap:pretty}'+
  /* medicine card: the edit pencil stays at the top right beside the name on narrow phones; actions take the full row below */
  ':root:root #screen .entry.medicate{display:grid;grid-template-columns:auto minmax(0,1fr) auto;column-gap:12px;row-gap:12px;align-items:center}'+
  ':root:root #screen .entry.medicate>:not(.entry-emoji):not(.entry-text):not(.pd-edit){grid-column:1/-1}'+
  /* 帳號與資料安全: four settings tiles as two by two; the framed buttons that followed each other become one grouped list */
  '.modal .cl-tools:has(>[data-pd-home-layout]):not(:has(>.cl-tile:nth-child(5))){grid-template-columns:repeat(2,minmax(0,1fr))!important}'+
  '.modal .cl-tools:has(>[data-pd-home-layout]):not(:has(>.cl-tile:nth-child(5)))>.cl-tile{grid-column:auto!important}'+
  ':root:root '+A+'>.button.wide{display:flex;align-items:center;justify-content:flex-start;gap:8px;text-align:start;position:relative;padding-inline:16px 40px!important;min-height:52px}'+
  A+'>.button.wide::after{content:"›";position:absolute;inset-inline-end:16px;top:50%;transform:translateY(-54%);font-size:22px;font-weight:400;line-height:1;opacity:.65}'+
  ':root:root:root '+A+'>'+R+'{background:'+T+'!important;color:var(--green)!important;font-weight:600}'+
  ':root:root:root '+A+'>'+R+'+'+R+'{margin-top:-1px!important;border-top-left-radius:0!important;border-top-right-radius:0!important}'+
  ':root:root:root '+A+'>'+R+':has(+'+R+'){margin-bottom:0!important;border-bottom-left-radius:0!important;border-bottom-right-radius:0!important}';
 document.head.append(s)})();
/* ======================= Owner 11/24 round 1, batch 2: home in four layers, 「＋記一筆」, floating save notice =======================
   docs/CLAUDE_ROUND30_PLAN_20261124.md items 2–6 and 11. The home reads top-down in four layers:
   1 a compact pet card; 2 今日照護 (today's tasks, each completed with one tap, plus a four-cell status for 飲食／喝水／排泄／體重);
   3 今日快記, a 2×2 of 飲食補給／排泄／精神與異常／體重; 4 近期動態, switchable between 本週健康 and 回憶.
   Everything else on the home page (今天的摘要, 快速記錄, 梳理 and so on) moves intact into one 「更多」 fold. Nothing is deleted:
   every button keeps its element and data-action, and the fold remembers whether it was open.
   「＋記一筆」 floats above the tab bar on every page and hides while a sheet is open. Re-tapping the current tab scrolls back
   to the top, which the app's tab handler already does. The 「已記錄…復原」 notices stop pushing the page down: they float above
   the tab bar for 6 seconds (or the 提示訊息停留 setting, 3–15 s), then shrink to a small undo chip that stays until the
   app clears it. Only the undo button takes taps; the rest of the notice lets taps through to the page underneath. */
function pdT(zh,en){return uiCopy(zh,en)}
function pdStore(k,v){try{if(v===undefined)return localStorage.getItem(k);localStorage.setItem(k,v)}catch(e){/* private mode: fall back to defaults */}return null}
function pdHomeOn(){const p=currentPet();return !!p&&!isMemorialPet(p)}
function pdHm(iso){const d=new Date(iso);return isNaN(d)?'':String(d.getHours()).padStart(2,'0')+':'+String(d.getMinutes()).padStart(2,'0')}
function pdMd(day){const m=String(day||'').match(/^\d{4}-(\d{2})-(\d{2})$/);return m?Number(m[1])+'/'+Number(m[2]):''}
function pdEl(tag,cls,html){const e=document.createElement(tag);if(cls)e.className=cls;if(html!=null)e.innerHTML=html;return e}
const PD_IC_TXT={bowl:'🍽️',drop:'💧',stool:'💩',paw:'🐾',scale:'⚖️',calendar:'📅',hospital:'🏥',warn:'⚠️',book:'📖',receipt:'🧾',yarn:'🧶',scissors:'✂️',pill:'💊',gift:'🎁'};
function pdIc(n){return '<span class="pd-ic" data-ic="'+n+'" aria-hidden="true">'+(PD_IC_TXT[n]||'•')+'</span>'}
const PD_REAL=r=>!['unobserved','unknown'].includes(r.status);
/* 2 today's status: what has been logged today, each cell opening the form that logs it */
function pdTodayStatus(){const t=localDate(),p=currentPet(),rows=k=>observationRows(k,p,t).filter(PD_REAL);
 const food=rows('appetite'),water=rows('water'),stool=rows('stool').filter(r=>r.status!=='none'),urine=rows('urine').filter(r=>r.status!=='none');
 const elimDone=rows('stool').length||rows('urine').length,w=weightRecords(),lw=w.at(-1),wToday=lw&&lw.occurred_on===t;
 const cells=[['food','bowl',pdT('飲食','Food'),food.length?pdHm(food[0].occurred_at):'','obsGroup','diet'],
  ['water','drop',pdT('喝水','Water'),water.length?pdHm(water[0].occurred_at):'','obsGroup','diet'],
  ['elim','paw',pdT('排泄','Potty'),elimDone?pdT((stool.length+urine.length)+' 次',(stool.length+urine.length)+'×'):'','obsGroup','elimination'],
  ['weight','scale',pdT('體重','Weight'),wToday?weightNumber(lw.weight_kg)+' kg':'','quickWeight','']];
 const g=pdEl('div','pd-status');g.dataset.pdStatus='';g.setAttribute('role','group');g.setAttribute('aria-label',pdT('今天的狀態','Today so far'));
 const ready=observationsReady();
 g.innerHTML=cells.map(([k,ic,label,v,act,id])=>'<button type="button" class="pd-stat'+(v?' is-done':'')+'" data-pd-stat="'+k+'" data-pd-act="'+act+'"'+(id?' data-pd-id="'+id+'"':'')+(id&&!ready?' disabled':'')+
  ' aria-label="'+esc(label+' '+(v||pdT('＋ 記錄','＋ Log'))+'：'+(v?(k==='elim'?pdT('便便 '+stool.length+'、尿尿 '+urine.length,'poop '+stool.length+', pee '+urine.length):pdT('已記錄 ','logged ')+v):pdT('還沒記錄，點一下記錄','not logged yet, tap to log')))+'"><span class="pd-stat-k">'+pdIc(ic)+esc(label)+'</span><span class="pd-stat-v">'+(v?'<span class="pd-stat-ok" aria-hidden="true">✓</span>'+esc(v):esc(pdT('＋ 記錄','＋ Log')))+'</span></button>').join('');
 return g}
/* 4 近期動態: this week's health or the latest memory */
const PD_FEED_KEY='pawdays-pd-home-feed',PD_MOOD_EMO={happy:'🥰',calm:'🌿',playful:'🎾',tired:'😴',other:'💛'};
function pdSpark(rows){const v=rows.map(r=>Number(r.weight_kg)),lo=Math.min(...v),hi=Math.max(...v),span=hi-lo||1,W=240,H=44,n=v.length;
 const pts=v.map((y,i)=>[n===1?W/2:6+i*(W-12)/(n-1),H-6-(y-lo)/span*(H-12)]);
 return '<svg class="pd-spark" viewBox="0 0 '+W+' '+H+'" preserveAspectRatio="none" role="img" aria-label="'+esc(pdT('近 7 天體重 ','Weight, last 7 days: ')+v.map(weightNumber).join(' → ')+' kg')+'"><polyline fill="none" stroke="currentColor" stroke-width="2.2" stroke-linejoin="round" stroke-linecap="round" vector-effect="non-scaling-stroke" points="'+pts.map(p=>p.map(x=>x.toFixed(1)).join(',')).join(' ')+'"/><circle cx="'+pts.at(-1)[0].toFixed(1)+'" cy="'+pts.at(-1)[1].toFixed(1)+'" r="3.4" fill="currentColor"/></svg>'}
function pdFeedHealth(){const t=localDate(),from=addDays(t,-6),w=weightRecords(),week=w.filter(r=>r.occurred_on>=from&&r.occurred_on<=t),lw=w.at(-1);
 let wHtml;
 if(week.length>=2)wHtml='<div class="pd-feed-row"><span class="pd-feed-k">'+pdIc('scale')+esc(pdT('體重','Weight'))+'</span><strong>'+weightNumber(week.at(-1).weight_kg)+' kg</strong></div>'+pdSpark(week);
 else if(lw)wHtml='<div class="pd-feed-row"><span class="pd-feed-k">'+pdIc('scale')+esc(pdT('體重','Weight'))+'</span><strong>'+weightNumber(lw.weight_kg)+' kg</strong></div><p class="pd-feed-hint">'+esc(week.length===1?pdT('再記 1 筆就能看到這週的變化','Log one more to see this week’s trend'):pdT('上次記錄在 '+pdMd(lw.occurred_on)+'，這週還沒量','Last logged '+pdMd(lw.occurred_on)+'; none this week yet'))+'</p>';
 else wHtml='<div class="pd-feed-row"><span class="pd-feed-k">'+pdIc('scale')+esc(pdT('體重','Weight'))+'</span><button type="button" class="mini-link" data-pd-act="quickWeight">'+esc(pdT('記第一筆','Log the first one'))+'</button></div>';
 const r=routineRows().find(x=>!x.paused),v=upcomingVisits()[0];
 const care=r?'<div class="pd-feed-row"><span class="pd-feed-k">'+pdIc('calendar')+esc(pdT('下次照護','Next care'))+'</span><span class="pd-feed-v">'+esc(r.title)+pdT('・',' · ')+esc(routineDueText(r))+'</span></div>':'';
 const visit=v?'<div class="pd-feed-row"><span class="pd-feed-k">'+pdIc('hospital')+esc(pdT('回診','Vet visit'))+'</span><span class="pd-feed-v">'+esc(pdMd(localDate(new Date(v.next_visit_at))))+'</span></div>':'';
 return wHtml+care+visit+'<div class="pd-feed-more"><button type="button" class="mini-link" data-pd-act="goTab" data-pd-id="health">'+esc(pdT('看健康頁','Open Health'))+' ›</button></div>'}
function pdFeedMemory(){const d=owned('diary_entries').slice().sort((a,b)=>String(b.occurred_on).localeCompare(String(a.occurred_on))||String(b.created_at||'').localeCompare(String(a.created_at||'')))[0];
 if(!d)return '<p class="pd-feed-hint">'+esc(pdT('還沒有日記，寫下今天的一件小事吧','No journal entry yet. Write one small thing about today.'))+'</p><div class="pd-feed-more"><button type="button" class="mini-link" data-pd-act="addDiary">'+esc(pdT('寫第一篇','Write the first one'))+' ›</button></div>';
 const note=String(d.note||'').trim()||pdT('（沒有文字）','(no text)');
 return '<button type="button" class="pd-memory" data-pd-act="goTab" data-pd-id="diary" aria-label="'+esc(pdT('打開回憶：','Open memories: ')+pdMd(d.occurred_on)+' '+note.slice(0,40))+'"><span class="pd-memory-emo" aria-hidden="true">'+(PD_MOOD_EMO[d.mood]||'📖')+'</span><span class="pd-memory-t"><small>'+esc(pdMd(d.occurred_on))+'</small><span class="pd-memory-note">'+esc(note)+'</span></span><span class="pd-memory-go" aria-hidden="true">›</span></button>'}
function pdFeedPaint(sec){const v=pdStore(PD_FEED_KEY)==='memory'?'memory':'health';
 for(const b of sec.querySelectorAll('[data-pd-feed]'))b.setAttribute('aria-pressed',String(b.dataset.pdFeed===v));
 const body=sec.querySelector('.pd-feed-body');body.dataset.view=v;body.innerHTML=v==='memory'?pdFeedMemory():pdFeedHealth()}
function pdFeed(){const s=pdEl('section','pd-feed');s.setAttribute('aria-label',pdT('近期動態','Recently'));
 s.innerHTML='<div class="pd-sec-head"><h3>'+esc(pdT('近期動態','Recently'))+'</h3></div><div class="pd-seg" role="group" aria-label="'+esc(pdT('近期動態要看的內容','What to show'))+'"><button type="button" data-pd-feed="health">'+esc(pdT('本週健康','This week'))+'</button><button type="button" data-pd-feed="memory">'+esc(pdT('回憶','Memories'))+'</button></div><div class="pd-feed-body" aria-live="polite"></div>';
 pdFeedPaint(s);return s}
/* 「前往補填」 from the empty emergency card: open the pet editor at the 晶片 field. */
document.addEventListener('click',e=>{const b=e.target.closest?.('[data-pd-fill=emergency]');if(!b)return;const t0=Date.now();
 const go=()=>{const f=document.querySelector('.modal form[data-form=petEdit] [name=em_chip]');if(!f){if(Date.now()-t0<1500)setTimeout(go,60);return}
  for(let d=f.closest('details');d;d=d.parentElement?.closest('details'))d.open=true;f.scrollIntoView({block:'center'});try{f.focus({preventScroll:true})}catch(x){}};
 setTimeout(go,60)});
document.addEventListener('click',e=>{const b=e.target.closest?.('[data-pd-feed]');if(!b)return;pdStore(PD_FEED_KEY,b.dataset.pdFeed);const s=b.closest('.pd-feed');if(s)pdFeedPaint(s)});
/* owner 11/24 20:10: home is three sections — 下次回診／釘選備忘 pinned above the pet card, the pet card, 今日待辦. Every other block is
   chosen in 設定 →「首頁顯示與排序」; a hidden block is not drawn on home but keeps its features (they stay in the DOM, hidden, and in other pages) */
const PD_HS_IDS=['tasks','quick','feed','summary','shortcuts'];
const PD_HS_NAME={pins:['下次回診與釘選備忘','Next visit and pinned notes'],tasks:['今日待辦','Today’s to-dos'],quick:['今日快記','Quick log'],feed:['近期動態','Recently'],summary:['今天的摘要與工具','Today summary and tools'],shortcuts:['快速記錄','Quick records']};
function pdHsKey(){return 'pawdays-home-show:'+b11Scope()}
function pdHsDefault(){return {show:{pins:true,tasks:true,quick:false,feed:false,summary:false,shortcuts:false},order:PD_HS_IDS.slice()}}
const PD_HS_MEM=new Map();/* the last saved choice for this session, for browsers whose storage keeps nothing */
function pdHomePrefs(){const d=pdHsDefault(),v=b11Read(pdHsKey(),null)??PD_HS_MEM.get(pdHsKey());if(!v||typeof v!=='object')return d;
 for(const k of Object.keys(d.show))if(typeof v.show?.[k]==='boolean')d.show[k]=v.show[k];
 if(Array.isArray(v.order)&&v.order.length===PD_HS_IDS.length&&PD_HS_IDS.every(k=>v.order.includes(k)))d.order=v.order.slice();return d}
function pdHomeSave(p){const v={show:{...p.show},order:p.order.slice()};b11Write(pdHsKey(),v);if(b11Read(pdHsKey(),null))PD_HS_MEM.delete(pdHsKey());else PD_HS_MEM.set(pdHsKey(),v)}
/* shows every block (the same as switching all of them on in settings) */
window.pdHomeShowAll=function(){const p=pdHomePrefs();for(const k of Object.keys(p.show))p.show[k]=true;pdHomeSave(p);render()};
function pdHomeBuild(s,pet,obs){
 /* the compact pet card: the two actions share one row under the name */
 pet.classList.add('pd-compact');const hd=pet.querySelector('.hero>div'),pp=hd?.querySelector(':scope>[data-action=petProfile]'),em=hd?.querySelector(':scope>[data-action=emergencySheet]');
 if(pp&&em&&!hd.querySelector('.pd-hero-actions')){const w=pdEl('div','pd-hero-actions');pp.before(w);w.append(pp,em)}
 /* 今日待辦: 「＋新增照護」 opens a chooser with the four quick records and the routine form */
 let tasks=s.querySelector(':scope>.today-tasks');
 if(!tasks){tasks=pdEl('section','pd-today-card');tasks.setAttribute('aria-label',pdT('今日待辦','Today’s to-dos'));
  tasks.innerHTML='<div class="pd-sec-head"><h3>'+esc(pdT('今日待辦','Today’s to-dos'))+'</h3><button type="button" class="mini-button" data-pd-act="careAdd">'+esc(pdT('＋ 新增照護','＋ Add care'))+'</button></div><p class="pd-empty">'+esc(pdT('今天沒有待辦','Nothing due today'))+'</p>';
  pet.after(tasks)}
 tasks.classList.add('pd-today');
 const add=tasks.querySelector('.dose-head [data-action=addRoutine]');if(add){add.removeAttribute('data-action');add.dataset.pdAct='careAdd';add.setAttribute('aria-haspopup','dialog')}
 /* 今日快記: the observation cards with 梳理｜美容 in the fourth place */
 if(obs){const row=obs.querySelector(':scope>.section-row'),rem=row?.querySelector('[data-action=dailyReminder]');
  if(row&&!obs.querySelector(':scope>.pd-sec-head')){const h=pdEl('div','pd-sec-head');h.innerHTML='<h3>'+esc(pdT('今日快記','Quick log'))+'</h3>';if(rem)h.append(rem);row.before(h);pdOff(row)}
  const grid=obs.querySelector(':scope>.observation-grid'),groom=grid?.querySelector(':scope>[data-action=groomingMenu]');if(groom&&groom!==grid.lastElementChild)grid.append(groom)}
 const feed=pdFeed();feed.dataset.pdBlk='feed';s.append(feed)}
/* which section a direct child of #screen belongs to (decided once and remembered on the node) */
function pdBlk(c){if(c.dataset.pdBlk)return c.dataset.pdBlk;let k;
 if(c.matches('.heading'))k='head';
 else if(c.matches('[role=alert],[data-launch-prompt]'))k='top';
 else if(c.matches('[data-r17-home-pins],.visit-card,.r25-banner,[data-b19-birthday],.mc-expiry'))k='pins';
 else if(c.matches('.pet-overview'))k='pet';
 else if(c.matches('.today-tasks,.pd-today-card,.routine-today'))k='tasks';
 else if(c.matches('.daily-observations'))k='quick';
 else if(c.matches('.pd-feed'))k='feed';
 else if(c.matches('.daily-shortcuts')||c.matches('.section-row')&&c.nextElementSibling?.matches('.daily-shortcuts'))k='shortcuts';
 else if(c.matches('.card-note:not(.pd-note)')&&!c.querySelector('button')&&/測試版|test version|beta/i.test(c.textContent)){c.classList.add('pd-note');k='note'}
 else if(c.matches('.pd-note'))k='note';
 else if(c.matches('[data-shared-pet],.home-groups,.card-note,[role=status]:not(.pd-snack)'))k='notice';
 else k='summary';
 c.dataset.pdBlk=k;return k}
function pdHomePlace(s){const p=pdHomePrefs();let off=s.querySelector(':scope>.pd-home-off');
 if(!off){off=pdEl('div','pd-home-off');off.hidden=true;off.setAttribute('aria-hidden','true');s.append(off)}
 const by={};for(const c of [...s.children,...off.children]){if(c===off||c.matches('.pd-snack'))continue;(by[pdBlk(c)]||=[]).push(c)}
 const g=k=>by[k]||[],shown=k=>k==='pins'?p.show.pins:p.show[k];
 const want=[...g('top'),...(shown('pins')?g('pins'):[]),...g('head'),...g('pet'),...p.order.flatMap(k=>shown(k)?g(k):[]),...g('notice'),...g('note'),off,...s.querySelectorAll(':scope>.pd-snack')];
 const hide=['pins',...PD_HS_IDS].filter(k=>!shown(k)).flatMap(g);
 for(const n of hide)if(n.parentElement!==off)off.append(n);
 want.forEach((n,i)=>{if(s.children[i]!==n)s.insertBefore(n,s.children[i]||null)})}
function pdHome3(s){if(!pdHomeOn())return;const pet=s.querySelector(':scope>.pet-overview');if(!pet)return;
 if(!s.querySelector('.pd-feed'))pdHomeBuild(s,pet,s.querySelector(':scope>.daily-observations'));
 /* documents about to expire are an important reminder: they join the pinned strip */
 for(const e of s.querySelectorAll('[data-mc-home]>.mc-expiry'))s.append(e);pdHomePlace(s)}
/* 「＋新增照護」: the four quick records, then a new care routine */
function pdCareAdd(){modal(pdT('新增照護','Add care'),'<p class="caption">'+esc(pdT('記下今天的狀態，或建立新的例行照護。','Log today’s basics, or set up a new care routine.'))+'</p>'+pdTodayStatus().outerHTML+
 '<button type="button" class="button outline wide pd-care-routine" data-action="addRoutine">'+esc(pdT('新增例行照護（洗澡、驅蟲、剪指甲…）','New care routine (bath, deworming, nail trim…)'))+'</button>')}
/* one weight sheet: the 體重工具 tile opens the same quick weight form; 抱著秤量、目標、圖表界線 sit in a row inside it */
document.addEventListener('click',e=>{const b=e.target.closest?.('#screen [data-action=r17Hold]');if(!b)return;e.preventDefault();e.stopImmediatePropagation();handleAction('quickWeight')},true);
document.addEventListener('click',e=>{const b=e.target.closest?.('.pd-wtools [data-action]');if(!b)return;const v=b.closest('.modal')?.querySelector('form[data-form=quickWeight] [name=weight_value]');
 if(v&&String(v.value).trim()){e.preventDefault();e.stopImmediatePropagation();toast(pdT('請先儲存或清除這次的體重，再開啟工具','Save or clear this weight first, then open the tool'),'warning')}},true);
const PD_WTOOLS=[['r17Hold','⚖️','抱著秤量','Weigh while holding'],['r17Target','🧭','目標體重','Target weight'],['weightAxis','↕','圖表界線','Chart range']];
function pdWtools(m){const f=m.querySelector('form[data-form=quickWeight]');if(!f||m.querySelector('.pd-wtools'))return;
 const w=pdEl('div','pd-wtools');w.dataset.pdWtools='';w.setAttribute('role','group');w.setAttribute('aria-label',pdT('體重工具','Weight tools'));
 w.innerHTML='<span class="pd-wtools-t">'+esc(pdT('體重工具','Weight tools'))+'</span>'+PD_WTOOLS.map(([a,ic,z,en])=>'<button type="button" class="button outline" data-action="'+a+'"><span aria-hidden="true">'+ic+'</span> '+esc(pdT(z,en))+'</button>').join('');f.after(w)}
/* 設定 →「首頁顯示與排序」: switches and ↑↓ for each block; the pet card is always shown */
function pdHsRow(p,k,i,n){const nm=pdT(...PD_HS_NAME[k]);
 return '<li data-pd-hs="'+k+'"><label class="check-row pd-hs-sw"><input type="checkbox" role="switch" data-pd-home-show="'+k+'"'+(p.show[k]?' checked':'')+'> <span>'+esc(nm)+'</span></label>'+
  (i<0?'<small class="pd-hs-fix">'+esc(pdT('固定在名片上方','Above the pet card'))+'</small>':'<span class="home-order-btns"><button type="button" class="mini-button" data-pd-act="homeMove" data-pd-id="'+k+'|up"'+(i?'':' disabled')+' aria-label="'+esc(pdT(nm+'往上移',nm+' up'))+'">↑</button><button type="button" class="mini-button" data-pd-act="homeMove" data-pd-id="'+k+'|down"'+(i<n-1?'':' disabled')+' aria-label="'+esc(pdT(nm+'往下移',nm+' down'))+'">↓</button></span>')+'</li>'}
function pdHsHtml(){const p=pdHomePrefs();
 return '<h4>'+esc(pdT('首頁顯示項目與排序','What home shows, and in what order'))+'</h4><p class="caption">'+esc(pdT('關掉的項目不會出現在首頁，功能和資料都還在。','Hidden items leave home only; their features and records stay.'))+'</p>'+
  '<ol class="pd-home-order">'+pdHsRow(p,'pins',-1,0)+'<li class="pd-hs-lock"><span>🔒 '+esc(pdT('毛孩名片（一定顯示）','Pet card (always shown)'))+'</span></li>'+p.order.map((k,i)=>pdHsRow(p,k,i,p.order.length)).join('')+'</ol>'+
  '<button type="button" class="button secondary wide" data-pd-act="homeReset">'+esc(pdT('恢復預設（只顯示釘選、名片、今日待辦）','Reset (pinned, pet card, to-dos only)'))+'</button>'}
function pdHsPaint(m,focus){const box=m.querySelector('[data-pd-home-set]');if(!box)return;box.innerHTML=pdHsHtml();if(focus)box.querySelector(focus)?.focus()}
function pdHsSheet(m){const ol=m.querySelector('ol[data-home-order]');if(!ol||m.querySelector('[data-pd-home-set]'))return;
 const box=pdEl('div','pd-home-set');box.dataset.pdHomeSet='';const h=ol.previousElementSibling;if(h?.matches('h4'))h.remove();ol.before(box);
 for(const x of [ol,m.querySelector('[data-action=homeOrderReset]')])x?.remove();const nt=box.nextElementSibling;if(nt?.matches('p.card-note'))nt.remove();
 box.addEventListener('change',e=>{const i=e.target.closest('[data-pd-home-show]');if(!i)return;const p=pdHomePrefs();p.show[i.dataset.pdHomeShow]=i.checked;
  try{pdHomeSave(p)}catch(err){i.checked=!i.checked;return toast(String(err.message||err),'error')}render();toast(pdT(i.checked?'已顯示在首頁':'已從首頁隱藏',i.checked?'Shown on home':'Hidden from home'),'success')});
 pdHsPaint(m)}
function pdHomeMove(spec){const [k,dir]=String(spec||'').split('|'),p=pdHomePrefs(),i=p.order.indexOf(k),j=dir==='up'?i-1:i+1;if(i<0||j<0||j>=p.order.length)return;
 [p.order[i],p.order[j]]=[p.order[j],p.order[i]];pdHomeSave(p);render();const m=document.querySelector('.modal');if(m)pdHsPaint(m,'[data-pd-id="'+k+'|'+dir+'"]:not([disabled]),[data-pd-id^="'+k+'|"]:not([disabled])')}
function pdHomeReset(){pdHomeSave(pdHsDefault());render();const m=document.querySelector('.modal');if(m)pdHsPaint(m,'[data-pd-act=homeReset]');toast(pdT('首頁已恢復預設','Home reset to default'),'success')}
/* when the summary block is hidden its tools stay one tap away in 設定 */
const PD_ACCT_TOOLS=[['mcNext','📅','近期待辦','Coming up'],['mcTodayLog','🕒','今日紀錄','Today’s log'],['mcAllPets','🐾','所有毛孩','All pets'],['r17Tools','🧰','照護工具箱','Care toolbox'],['insightOverview','📊','紀錄總覽','Records overview']];
function pdAcctTools(m,ap){if(m.querySelector('[data-pd-acct-tools]')||pdHomePrefs().show.summary||!currentPet())return;
 const w=pdEl('div','cl-panel fi-panel pd-acct-tools');w.dataset.pdAcctTools='';w.setAttribute('role','group');w.setAttribute('aria-label',pdT('工具與總覽','Tools and overview'));
 /* its own tile panel under the display tiles (11/24 D: it used to sit inside that grid as one squeezed cell) */
 w.innerHTML='<div class="cl-panel-title">'+esc(pdT('工具與總覽','Tools and overview'))+'</div><div class="cl-tools">'+PD_ACCT_TOOLS.map(([a,ic,z,en])=>'<button type="button" class="'+esc(ap.className)+'" data-action="'+a+'"><span class="cl-ic" aria-hidden="true">'+ic+'</span>'+esc(pdT(z,en))+'</button>').join('')+'</div>';
 const hl=m.querySelector('[data-pd-home-layout]')||ap;(hl.closest('.cl-panel')||hl).after(w);pdRelay(w.querySelector('.cl-tools'))}
/* 「＋記一筆」 */
function pdFabShow(){return pdHomeOn()&&!!document.querySelector('#screen')?.childElementCount&&!document.querySelector('#overlay .modal')&&!document.querySelector('.modal')&&!document.documentElement.hasAttribute('data-pd-typing')}
/* while a text field on the page has focus (the iPhone keyboard is up) 「＋記一筆」 steps aside and the save notice moves to the top of the visible area */
const PD_TYPING='input:not([type=checkbox]):not([type=radio]):not([type=button]):not([type=submit]):not([type=reset]):not([type=range]):not([type=file]):not([type=color]):not([type=hidden]),textarea,select,[contenteditable=""],[contenteditable=true]';
/* only fields on the page itself count (sheets already hide the FAB); a focus change that does not flip the state touches nothing */
function pdTyping(){const a=document.activeElement,on=!!(a?.matches?.(PD_TYPING)&&a.closest('#screen')),de=document.documentElement;if(on===de.hasAttribute('data-pd-typing'))return;if(on)de.setAttribute('data-pd-typing','');else de.removeAttribute('data-pd-typing');try{pdFab()}catch(e){/* layout only */}}
document.addEventListener('focusin',pdTyping);document.addEventListener('focusout',()=>setTimeout(pdTyping,0));
function pdFab(){const ph=document.querySelector('.phone');if(!ph)return;let b=document.getElementById('pd-fab');
 if(!b){b=pdEl('button','pd-fab');b.id='pd-fab';b.type='button';b.dataset.pdAct='fab';b.setAttribute('aria-haspopup','dialog');b.innerHTML='<span aria-hidden="true">＋</span>';ph.append(b)}
 const label=pdT('記一筆','Log something');if(b.getAttribute('aria-label')!==label)b.setAttribute('aria-label',label);
 const on=pdFabShow();if(b.hidden===on){b.hidden=!on;
  /* the sheet's return focus lands while the button is still hidden; hand it back once the sheet is gone (keyboard users) */
  const ae=document.activeElement;if(on&&b._pdRefocus&&(!ae||ae===document.body))b.focus({preventScroll:true});if(on)b._pdRefocus=false}const de=document.documentElement;if(on&&!de.hasAttribute('data-pd-fab'))de.setAttribute('data-pd-fab','');else if(!on&&de.hasAttribute('data-pd-fab'))de.removeAttribute('data-pd-fab');
 /* text set larger than standard: the button gets a row of its own under the page (styles in pd-fab-clear) */
 de.toggleAttribute('data-pd-fab-row',parseFloat(de.style.getPropertyValue('--r29-zoom'))>1);
 const tb=document.querySelector('.tabbar');if(tb){const h=tb.offsetHeight+'px';if(de.style.getPropertyValue('--pd-tab-h')!==h)de.style.setProperty('--pd-tab-h',h)}}
const PD_FAB_ITEMS=[['abnormal','warn','異常快記','Something’s off','嘔吐、精神不好時先記下時間','Vomiting or low energy: note the time first'],['quickWeight','scale','體重','Weight','',''],['addDiary','book','日記／照片','Journal / photo','',''],
 ['fundExpense','receipt','支出','Expense','',''],['play','yarn','開始玩耍計時','Start a play timer','',''],['groomingMenu','scissors','梳理／美容','Grooming','',''],['todayTasks','pill','用藥打卡','Medicine check-in','','']];
/* 多隻一起記: only when the current pet belongs to a local group of 2+ pets; opens the existing group form, nothing is written until 儲存 */
function pdFabGroup(){try{if(meta.mode!=='guest'||typeof readPetGroups!=='function')return null;const cur=currentPet();if(!cur)return null;
 return (readPetGroups().groups||[]).find(g=>{const ps=groupPets(g);return ps.length>=2&&ps.some(x=>x.id===cur.id)})||null}catch{return null}}
function pdFabSheet(){const g=pdFabGroup();const n=g?groupPets(g).length:0;
 const items=g?[PD_FAB_ITEMS[0],['groupLog','paw','多隻一起記','Log for several pets','「'+g.name+'」'+n+' 隻各記一筆','“'+g.name+'”: one entry for each of '+n+' pets',g.id],...PD_FAB_ITEMS.slice(1)]:PD_FAB_ITEMS;
 modal(pdT('記一筆','Log something'),'<div class="pd-fab-list" role="list">'+items.map(([a,ic,z,e,hz,he,gid])=>'<button type="button" role="listitem" class="button outline wide pd-fab-item" data-pd-act="'+a+'"'+(gid?' data-pd-id="'+esc(gid)+'"':'')+'>'+pdIc(ic)+'<span class="pd-fab-t">'+esc(pdT(z,e))+(hz?'<small>'+esc(pdT(hz,he))+'</small>':'')+'</span></button>').join('')+'</div>')}
async function pdAct(a,id){
 if(a==='fab'){const fb=document.getElementById('pd-fab');if(fb)fb._pdRefocus=true;return pdFabSheet()}
 if(a==='homeMove')return pdHomeMove(id);if(a==='homeReset')return pdHomeReset();
 const inSheet=!!document.querySelector('.modal [data-pd-act="'+a+'"]');if(inSheet)close();
 if(a==='goTab'){meta.tab=id;const sc=document.getElementById('screen');if(sc)sc.scrollTop=0;return render()}
 if(a==='obsGroup')return handleAction('observationGroup',id);
 if(a==='abnormal')return handleAction('observationGroup','vomit');
 if(a==='play'){meta.tab='walk';const sc=document.getElementById('screen');if(sc)sc.scrollTop=0;render();if(walkSessionOpen()||readWalkDraft()||isMemorialPet(currentPet()))return;await handleAction('activityType','play');return handleAction('walkToggle')}
 if(a==='careAdd')return pdCareAdd();
 if(a==='groupLog'&&id)return handleAction('petGroupRecord',id);
 if(['quickWeight','addDiary','fundExpense','groomingMenu','todayTasks'].includes(a))return handleAction(a,id)}
document.addEventListener('click',async e=>{const b=e.target.closest?.('[data-pd-act]');if(!b||b.disabled)return;e.preventDefault();
 try{await pdAct(b.dataset.pdAct,b.dataset.pdId||undefined)}catch(err){toast(String(err?.message||err),'error')}});
/* floating save notice */
const PD_WEIGHT_UNDO_MS=30000;const PD_SNACK_SEEN=new Map();let pdSnackT=0,pdSnackNew=0,pdDupText='';
/* the plain toast that says the same thing as a fresh save notice (「已記錄 1 項：喝水」) fades out; error and warning toasts always stay */
function pdToastDedupe(){const tt=document.getElementById('toast');if(!tt)return;
 if(tt.classList.contains('pd-toast-dup')&&tt.textContent!==pdDupText)tt.classList.remove('pd-toast-dup');
 if(Date.now()-pdSnackNew<1500&&tt.classList.contains('show')&&!['error','warning'].includes(tt.dataset.tone)&&!tt.classList.contains('pd-toast-dup')&&/已記錄|已儲存|recorded|saved/i.test(tt.textContent)){pdDupText=tt.textContent;tt.classList.add('pd-toast-dup')}}
function pdSnackKey(n){if(n.querySelector('[data-action=observationUndo]')){const u=meta.observationUndo;return 'o:'+(u?.batch||[u]).map(x=>x?.id).join()}
 if(n.querySelector('[data-action=weightUndo]'))return 'w:'+(meta.quickWeightUndo?.row?.id||'');if(n.querySelector('[data-action=routineUndo]'))return 'r:'+(meta.routineUndo?.recordId||'');return 't:'+n.textContent}
function pdSnack(){const s=document.getElementById('screen');if(!s)return;pdToastDedupe();
 const notes=[...s.querySelectorAll('.observation-saved,.quick-weight-saved')].filter(n=>!n.parentElement.matches('.pd-snack'));let box=s.querySelector(':scope>.pd-snack');
 if(notes.length&&!box){box=pdEl('div','pd-snack');s.append(box)}const de=document.documentElement;
 if(box&&!notes.length&&!box.childElementCount){box.remove();box=null}if(!box){if(de.style.getPropertyValue('--pd-snack-h'))de.style.removeProperty('--pd-snack-h');return}
 for(const n of notes)box.append(n);if(box.nextElementSibling)s.append(box);
 const now=Date.now(),pref=Number((typeof r29Read==='function'&&r29Read().toastSec)||0),dur=(pref>0?pref:6)*1000;/* 提示訊息停留 (long = 6 s, custom 3–15 s) wins; 6 s otherwise */let next=Infinity;
 for(const n of [...box.children]){const k=pdSnackKey(n);let t=PD_SNACK_SEEN.get(k);if(t==null){t=now;PD_SNACK_SEEN.set(k,t);pdSnackNew=now;pdToastDedupe()}
  /* V3-07: the weight undo chip no longer follows you from page to page for minutes — it goes 30 s after the save (the weight stays; it can still be deleted from 健康) */
  if(k[0]==='w'&&now-t>=PD_WEIGHT_UNDO_MS){if(meta.quickWeightUndo?.row?.id===k.slice(2))meta.quickWeightUndo=null;PD_SNACK_SEEN.delete(k);n.remove();continue}
  const min=now-t>=dur;if(n.classList.contains('pd-snack-min')!==min)n.classList.toggle('pd-snack-min',min);if(!min)next=Math.min(next,t+dur-now);if(k[0]==='w')next=Math.min(next,t+PD_WEIGHT_UNDO_MS-now)}
 if(!box.childElementCount){box.remove();if(de.style.getPropertyValue('--pd-snack-h'))de.style.removeProperty('--pd-snack-h');return}
 const h=box.offsetHeight+'px';if(de.style.getPropertyValue('--pd-snack-h')!==h)de.style.setProperty('--pd-snack-h',h);
 if(next<Infinity){clearTimeout(pdSnackT);pdSnackT=setTimeout(pdSnack,next+30)}}
/* 11 a sheet that opens already filled in (梳理, 心情) only asks 「放棄修改」 after a real change */
{const base=handleAction;handleAction=async function(action,...a){const r=await base.call(this,action,...a);
 if(action==='groomingDiary'||action==='moodDiary'){const m=document.querySelector('.modal');if(m&&m.querySelector('form[data-form=diary]'))m._initial=modalDraftSnapshot(m)}return r}}
{const base=pdLayout;pdLayout=function(){base();const s=document.getElementById('screen');
 try{if(s&&meta.tab==='home')pdHome3(s)}catch(e){/* layout only; never block the app */}
 try{pdSnack()}catch(e){/* layout only */}try{pdFab()}catch(e){/* layout only */}}}
document.addEventListener('keydown',e=>{if(e.key==='Escape')queueMicrotask(()=>{try{pdFab()}catch(err){/* layout only */}})});
(function(){if(document.getElementById('pd-home4'))return;const s=document.createElement('style');s.id='pd-home4';
 const SEC='var(--pd-gap-section,16px)',GR='var(--pd-gap-group,12px)',G='var(--pd-gap,8px)',H='var(--pd-h,44px)';
 s.textContent=
  /* 1 compact pet card: 64 px avatar, name and one line of details, the two actions side by side, the dates in one row */
  ':root:root #screen>.pet-overview.pd-compact{margin-bottom:'+SEC+'}'+
  ':root:root #screen>.pd-compact .hero{padding:14px 16px;gap:14px;align-items:center}'+
  ':root:root:root #screen>.pd-compact .hero .avatar{width:64px;height:64px;font-size:34px}'+
  ':root:root:root #screen>.pd-compact .hero .avatar-edit{width:26px;height:26px;right:-4px!important;bottom:-4px!important}'+
  ':root:root #screen>.pd-compact .hero h2{font-size:22px;line-height:1.2;margin:0}'+
  ':root:root #screen>.pd-compact .hero p{margin:2px 0 0;line-height:1.4}'+
  '.pd-hero-actions{display:flex;gap:'+G+';margin-top:10px}'+
  ':root:root:root:root .pd-hero-actions>.mini-button{flex:1 1 0;width:auto;min-width:0;margin:0!important;padding:8px 10px!important;min-height:'+H+';white-space:nowrap;justify-content:center}'+
  ':root:root #screen>.pd-compact .pet-date-grid{grid-template-columns:repeat(4,minmax(0,1fr));gap:'+G+';padding:10px 16px 12px}'+
  ':root:root #screen>.pd-compact .pet-date-grid small{margin-bottom:2px;font-size:11px}:root:root #screen>.pd-compact .pet-date-grid strong{font-size:12px;overflow-wrap:normal;white-space:nowrap}'+
  ':root:root #screen>.pd-compact [data-human-age]{margin:0;font-size:12px}'+
  /* C200-101: English values ("Not filled in yet", "Birthday unknown") were cut off by nowrap; they wrap now. */
  'html[lang=en]:root #screen>.pd-compact .pet-date-grid strong{white-space:normal;overflow-wrap:break-word;line-height:1.2}'+
  '@media (max-width:379px){:root:root #screen>.pd-compact .pet-date-grid{grid-template-columns:repeat(2,minmax(0,1fr));row-gap:6px}}'+
  /* 2 今日照護: four status cells under today's tasks */
  ':root:root #screen>.pd-today{margin-bottom:'+SEC+'}'+
  '#screen>.pd-today-card{margin:0 0 '+SEC+';padding:16px;border:1px solid var(--line);border-radius:18px;background:var(--paper)}'+
  '.pd-status{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:'+G+';margin:'+GR+' 0}.pd-status:last-child{margin-bottom:0}'+
  ':root:root:root .pd-status>.pd-stat{display:flex;flex-direction:column;align-items:flex-start;justify-content:center;gap:4px;min-width:0;width:auto;min-height:56px;margin:0;padding:8px;border:1px solid var(--btn-edge,var(--green));border-radius:12px;background:var(--paper);color:var(--ink);font:inherit;text-align:left;cursor:pointer;box-shadow:none}'+
  '.pd-stat-k{display:flex;align-items:center;font-size:12px;font-weight:600;color:var(--muted);white-space:nowrap}.pd-stat-k .pd-ic{width:14px;height:14px;margin-inline-end:3px}'+
  '.pd-stat-v{max-width:100%;font-size:13px;font-weight:600;color:var(--muted);white-space:nowrap;overflow:hidden;text-overflow:ellipsis;font-variant-numeric:tabular-nums}'+
  ':root:root:root .pd-status>.pd-stat.is-done{background:var(--btn-tint,var(--green2))}.pd-stat.is-done .pd-stat-v{color:var(--green);font-weight:700}'+
  '.pd-stat-ok{margin-inline-end:3px}'+
  ':root:root:root .pd-status>.pd-stat:disabled{opacity:.55;cursor:default}'+
  '@media (max-width:359px){:root:root:root .pd-status>.pd-stat{padding:8px 5px}.pd-stat-v{font-size:12px}.pd-stat-k .pd-ic,.pd-stat-ok{display:none}}'+
  /* narrow phones: avatar and name on the first row, the two actions share the full width below */
  '@media (max-width:379px){:root:root #screen>.pd-compact .hero{display:grid;grid-template-columns:64px minmax(0,1fr);column-gap:14px;row-gap:0;align-items:center}#screen>.pd-compact .hero>.avatar{grid-row:1/3}#screen>.pd-compact .hero>div{display:contents}#screen>.pd-compact .hero>div>*{grid-column:2;min-width:0}#screen>.pd-compact .hero>div>h2{align-self:end}#screen>.pd-compact .hero>div>p{align-self:start}:root:root #screen>.pd-compact .hero>div>.pd-hero-actions{grid-column:1/-1;margin-top:12px}}'+
  /* section heads: title left, action right, centred on one line */
  '.pd-sec-head{display:flex;align-items:center;justify-content:space-between;gap:'+G+';min-height:'+H+';margin:0 0 '+G+'}'+
  '.pd-sec-head>h3{margin:0;font-size:18px;line-height:1.3;min-width:0}'+
  ':root:root .pd-sec-head>:is(.button,.mini-button){margin:0!important;width:auto;flex:none}'+
  ':root:root #screen>.daily-observations{margin-bottom:'+SEC+'}'+
  /* 3 the 體重 card matches the observation cards */
  ':root:root:root .observation-grid .pd-obs-tile{display:flex;flex-direction:column;justify-content:flex-start;align-items:stretch;text-align:left;padding:14px 14px 14px 16px;min-height:0;margin:0;background:#eaf1f7;color:var(--ink)}'+
  '[data-theme=dark] .observation-grid .pd-obs-tile.pd-obs-tile.pd-obs-tile{background:#3f5566}'+
  ':root:root .observation-grid .pd-obs-tile>strong{position:relative;display:flex;align-items:center;width:100%;padding-right:28px;line-height:1.35}'+
  ':root:root .observation-grid .pd-obs-tile .record-plus{position:absolute;right:0;top:50%;transform:translateY(-50%);margin:0;line-height:1}'+
  ':root:root .observation-grid .pd-obs-tile .desc{display:block;margin-top:6px;line-height:1.45;font-variant-numeric:tabular-nums}'+
  ':root:root .observation-grid .pd-obs-tile .observation-last{display:block;margin-top:8px;line-height:1.5}'+
  '@media (max-width:359px){:root:root:root .observation-grid .pd-obs-tile{padding:12px 10px 12px 12px}:root:root .observation-grid .pd-obs-tile>strong{padding-right:20px}}'+
  /* 4 近期動態 */
  '#screen>.pd-feed{margin:0 0 '+SEC+';padding:16px;border:1px solid var(--line);border-radius:18px;background:var(--paper)}'+
  '.pd-seg{display:grid;grid-auto-flow:column;grid-auto-columns:minmax(0,1fr);gap:4px;padding:4px;margin:0 0 '+GR+';border-radius:14px;background:var(--btn-tint,var(--green2));border:1px solid var(--btn-edge,var(--green))}'+
  ':root:root:root .pd-seg>button{border:0;box-shadow:none;background:transparent;color:var(--green);border-radius:var(--pd-r-seg,10px);min-height:'+H+';width:auto;margin:0;padding:8px 6px;font:inherit;font-size:14px;font-weight:700;cursor:pointer}'+
  ':root:root:root .pd-seg>button[aria-pressed=true]{background:var(--action-bg,var(--green));color:var(--action-ink,#fff)}'+
  '.pd-feed-row{display:flex;align-items:center;justify-content:space-between;gap:'+G+';min-height:32px;font-size:14px}'+
  '.pd-feed-row+.pd-feed-row,.pd-spark+.pd-feed-row,.pd-feed-hint+.pd-feed-row{border-top:1px solid var(--line);padding-top:'+G+';margin-top:'+G+'}'+
  '.pd-feed-k{display:inline-flex;align-items:center;color:var(--muted);font-weight:600;white-space:nowrap}.pd-feed-row strong{font-variant-numeric:tabular-nums}'+
  '.pd-feed-v{text-align:right;min-width:0;overflow-wrap:anywhere}'+
  '.pd-spark{display:block;width:100%;height:44px;margin:4px 0 0;color:var(--green)}'+
  '.pd-feed-hint{margin:4px 0 0;font-size:13px;color:var(--muted)}'+
  '.pd-feed-more{display:flex;justify-content:flex-end;margin-top:4px}'+
  ':root:root .pd-feed .mini-link{min-height:'+H+';padding:0 4px;border:0;background:none;color:var(--green);font:inherit;font-size:14px;font-weight:700;cursor:pointer;width:auto;margin:0}'+
  ':root:root:root .pd-memory{display:flex;align-items:center;gap:'+GR+';width:100%;min-height:'+H+';margin:0;padding:12px;border:1px solid var(--btn-edge,var(--green));border-radius:14px;background:var(--paper);color:var(--ink);text-align:left;font:inherit;cursor:pointer;box-shadow:none}'+
  '.pd-memory-emo{font-size:28px;flex:none}.pd-memory-t{display:flex;flex-direction:column;gap:2px;min-width:0;flex:1}.pd-memory-t small{color:var(--muted);font-size:12px}'+
  '.pd-memory-note{display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden;font-size:14px;line-height:1.45}.pd-memory-go{font-size:22px;color:var(--muted);flex:none}'+
  /* three-section home, the 新增照護 chooser, the weight tools row and the home settings */
  '.pd-home-off{display:none!important}'+
  '#screen>.pd-today-card .pd-sec-head{display:flex;align-items:center;justify-content:space-between;gap:'+G+'}.pd-empty{margin:4px 0 0;color:var(--muted);font-size:14px}'+
  /* 用藥提醒 keeps clear of 「＋記一筆」 */
  'html[data-pd-fab] #screen>.today-tasks>.dose-head{justify-content:flex-start;gap:'+GR+'}'+
  'html[data-pd-fab] #screen>.today-tasks>.task-more{width:calc(100% - 68px)!important;max-width:calc(100% - 68px)}'+
  /* 320px: a task's 待吃藥／完成 button drops to its own line on the left, and section-title links keep 64px clear on the right, so 「＋記一筆」 at rest never covers them */
  '@media(max-width:359px){html[data-pd-fab] #screen>.today-tasks .task-entry>.entry-text{flex:1 1 100%}html[data-pd-fab] #screen :is(.section-row,.pd-sec-head){padding-right:64px}}'+
  '.modal .pd-status{grid-template-columns:repeat(2,minmax(0,1fr));margin:0 0 '+GR+'}:root:root .modal .pd-care-routine{margin-top:0}'+
  '.modal .pd-wtools{display:flex;flex-wrap:wrap;align-items:center;gap:'+G+';margin-top:'+GR+';padding-top:'+GR+';border-top:1px solid var(--line)}'+
  '.pd-wtools-t{flex-basis:100%;font-size:13px;color:var(--muted)}:root:root .modal .pd-wtools .button{flex:1 1 auto;width:auto;min-height:'+H+';margin:0;padding:8px 12px;background:var(--paper)!important}'+
  '.pd-home-order{list-style:none;margin:0 0 '+GR+';padding:0;display:grid;gap:'+G+'}'+
  '.pd-home-order>li{display:flex;align-items:center;justify-content:space-between;gap:'+G+';min-height:48px;padding:2px 8px;border:1px solid var(--line);border-radius:12px;background:var(--paper)}'+
  ':root:root .pd-home-order .pd-hs-sw{flex:1;min-height:'+H+';margin:0;display:flex;align-items:center;gap:'+G+'}.pd-hs-fix{color:var(--muted);font-size:12px}.pd-hs-lock{color:var(--muted)}'+
  '.pd-home-order .home-order-btns{display:flex;gap:6px}:root:root .pd-home-order .mini-button{min-width:'+H+';min-height:'+H+';margin:0}'+
  '.modal .pd-acct-tools{margin:'+GR+' 0}'+
  /* 「＋記一筆」: above the tab bar, right */
  ':root:root .pd-fab{position:absolute;z-index:46;right:16px;bottom:calc(var(--pd-tab-h,75px) + 16px);width:56px;height:56px;min-height:56px;margin:0;padding:0;border:0;border-radius:50%;display:grid;place-items:center;background:var(--action-bg,var(--green));color:var(--action-ink,#fff);font-size:30px;font-weight:400;line-height:1;box-shadow:0 6px 16px #10251f40,0 1px 3px #10251f33;cursor:pointer;-webkit-tap-highlight-color:transparent}'+
  '.pd-fab[hidden]{display:none!important}.pd-fab:active{transform:scale(.96)}.pd-fab:focus-visible{outline:3px solid var(--green);outline-offset:3px}'+
  /* the old always-on arrow steps aside (re-tap the current tab instead); the opt-in 「回到頂端」 display setting still shows its button, stacked above 「＋記一筆」 */
  'html[data-pd-fab] .b19-top{display:none!important}'+
  ':root[data-pd-fab] .r29-top.r29-top{right:22px;bottom:calc(var(--pd-tab-h,75px) + 16px + 56px + 12px)}'+
  ':root[data-pd-fab] #screen.body-area.body-area{padding-bottom:calc(56px + 16px + 24px)}'+
  '#toast.pd-toast-dup{opacity:0!important}'+
  /* the plain toast rises above 「＋記一筆」 and any floating save notice */
  'html[data-pd-fab] #overlay:not(:has(.modal-backdrop))~#toast{bottom:calc(var(--pd-tab-h,75px) + max(84px, var(--pd-snack-h,0px) + 28px))}'+
  '.modal .pd-fab-list{display:grid;gap:'+G+'}'+
  ':root:root:root .modal .pd-fab-item{display:flex;align-items:center;justify-content:flex-start;gap:'+GR+';min-height:52px;margin:0!important;padding:10px 16px!important;text-align:left}'+
  '.pd-fab-item .pd-ic{width:20px;height:20px;margin:0}.pd-fab-t{display:flex;flex-direction:column;gap:2px}.pd-fab-t small{font-size:12px;font-weight:400;opacity:.8}'+
  /* floating save notice: above the tab bar, never under 「＋記一筆」; only the undo button takes taps */
  '#screen>.pd-snack{position:absolute;z-index:45;left:16px;right:84px;bottom:calc(var(--pd-tab-h,75px) + 16px);display:flex;flex-direction:column;align-items:flex-start;gap:'+G+';margin:0;pointer-events:none}'+
  'html:not([data-pd-fab]) #screen>.pd-snack{right:16px}'+
  'html[data-pd-typing] #screen>.pd-snack{top:calc(var(--usable-viewport-top,0px) + 8px);bottom:auto;right:16px}'+
  ':root:root #screen>.pd-snack>.card-note{pointer-events:none;width:100%;margin:0!important;display:flex;align-items:center;flex-wrap:wrap;gap:4px 12px;padding:8px 8px 8px 14px;border-radius:14px;background:var(--success-bg,var(--paper));color:var(--success-ink,var(--ink));border:1px solid var(--success-line,var(--line));box-shadow:0 10px 24px #10251f33;font-size:14px;line-height:1.4;animation:pd-snack-in .18s ease-out}'+
  ':root:root:root #screen>.pd-snack>.card-note button{pointer-events:auto;margin:0 0 0 auto!important;min-height:'+H+';width:auto;flex:none}'+
  /* after the stay: a small pill around 復原 (the words stay in the page for screen readers, drawn at zero size) */
  ':root:root:root #screen>.pd-snack>.pd-snack-min{width:auto;padding:4px;gap:0;font-size:0;animation:none}'+
  ':root:root:root:root #screen>.pd-snack>.pd-snack-min button{margin:0!important;font-size:14px}'+
  '@keyframes pd-snack-in{from{opacity:0;transform:translateY(8px)}to{opacity:1;transform:none}}'+
  '@media (prefers-reduced-motion:reduce){#screen>.pd-snack>.card-note{animation:none}}';
 document.head.append(s)})();
/* ---- round 1 batch 3 ---- */
/* A 「＋記一筆」 steps aside while the page scrolls down and comes back on the way up or at the end, so it never sits on a button for long */
let pdFabY=0,pdFabRun=0,pdFabEl=null,pdFabTab='',pdFabTabT=0;
function pdFabTuck(on){const de=document.documentElement;if(de.hasAttribute('data-pd-fab-row'))on=false;if(on===de.hasAttribute('data-pd-fab-tuck'))return;if(on)de.setAttribute('data-pd-fab-tuck','');else de.removeAttribute('data-pd-fab-tuck')}
function pdFabScroll(e){const s=e.currentTarget,dy=s.scrollTop-pdFabY;pdFabY=s.scrollTop;pdFabRun=dy*pdFabRun>0?pdFabRun+dy:dy;/* how far it has gone this way: a slow finger moves only a few px at a time */
 pdFabRestSoon();
 const end=s.scrollTop+s.clientHeight>=s.scrollHeight-4,fab=document.getElementById('pd-fab');
 if(fab&&document.activeElement===fab||end||s.scrollTop<8||pdFabRun<-6)return pdFabTuck(false);
 if(Date.now()-pdFabTabT<600||dy>s.clientHeight*.8)return;/* a new tab restoring its place, or a jump: not the hand scrolling */
 if(pdFabRun>6)pdFabTuck(true)}
function pdFabBind(){const s=document.getElementById('screen');if(s&&s!==pdFabEl){pdFabEl?.removeEventListener('scroll',pdFabScroll);s.addEventListener('scroll',pdFabScroll,{passive:true});pdFabEl=s;pdFabY=s.scrollTop}
 if(pdFabTab!==meta.tab){pdFabTab=meta.tab;pdFabTabT=Date.now();pdFabTuck(false);if(s)pdFabY=s.scrollTop}}
document.addEventListener('focusin',e=>{if(e.target?.id==='pd-fab')pdFabTuck(false)});
/* once the page has stopped part-way, 「＋記一筆」 also steps aside if it would sit on words or a control there; going on up, or the top or end of the page, brings it back */
let pdFabRestT=0,pdFabHeld=false;
function pdFabRestSoon(){clearTimeout(pdFabRestT);pdFabRestT=setTimeout(pdFabRest,400)}
function pdFabRest(){const s=document.getElementById('screen'),f=document.getElementById('pd-fab'),de=document.documentElement;
 if(pdFabHeld||!s||!f||f.hidden||de.hasAttribute('data-pd-fab-tuck')||de.hasAttribute('data-pd-fab-row')||document.activeElement===f||f.matches(':active'))return;
 if(s.scrollTop<8||s.scrollTop+s.clientHeight>=s.scrollHeight-4||!pdFabCovers(s,f))return;
 pdFabRun=0;/* a tremble of a pixel or two must not bring it straight back */pdFabTuck(true)}
function pdFabCovers(s,f){const r=f.getBoundingClientRect(),bottom=s.getBoundingClientRect().bottom,over=(q,m)=>Math.min(q.right,r.right)-Math.max(q.left,r.left)>m&&Math.min(q.bottom,r.bottom,bottom)-Math.max(q.top,r.top)>m;
 const off=e=>{if(e.matches('.pd-snack,[hidden]'))return true;const q=e.getBoundingClientRect();if(q.width&&q.height&&!over(q,0))return true;const c=getComputedStyle(e);return c.display==='none'||c.visibility==='hidden'||c.opacity==='0'||c.clipPath==='inset(50%)'||e.checkVisibility?.()===false&&c.display!=='contents'};
 const w=document.createTreeWalker(s,NodeFilter.SHOW_ELEMENT|NodeFilter.SHOW_TEXT,n=>n.nodeType===1&&off(n)?NodeFilter.FILTER_REJECT:NodeFilter.FILTER_ACCEPT);
 for(let n;n=w.nextNode();){if(n.nodeType===1){const q=n.getBoundingClientRect();/* the button is round: a control that only meets the corner of its box is not covered */
   if(n.matches('button,a[href],summary,input,select,textarea')&&over(q,.99)&&document.elementFromPoint((Math.max(q.left,r.left)+Math.min(q.right,r.right))/2,(Math.max(q.top,r.top)+Math.min(q.bottom,r.bottom,bottom))/2)?.closest('#pd-fab'))return true;continue}
  if(!n.nodeValue.trim())continue;const g=document.createRange();g.selectNodeContents(n);if([...g.getClientRects()].some(q=>over(q,0)))return true}
 return false}
/* a finger still on the glass has not stopped yet */
document.addEventListener('touchstart',()=>{pdFabHeld=true},{capture:true,passive:true});
for(const k of ['touchend','touchcancel'])document.addEventListener(k,e=>{pdFabHeld=e.touches.length>0;if(!pdFabHeld)pdFabRestSoon()},{capture:true,passive:true});
/* keyboard: while it is out of the way Tab must still find it; focus then brings it into view (focusin above) */
document.addEventListener('keydown',e=>{if(e.key==='Tab')document.documentElement.setAttribute('data-pd-fab-keys','')},true);
document.addEventListener('pointerdown',()=>document.documentElement.removeAttribute('data-pd-fab-keys'),true);
document.addEventListener('focusout',e=>{if(e.target?.id==='pd-fab')pdFabRestSoon()});
/* C 看診準備包: a 30-day range next to 3／7／14 days, and 「存成圖片」 (a PNG drawn on this phone; nothing is uploaded) */
const PD_VET_NOTE='本摘要僅整理飼主紀錄，不提供醫療判斷';
function pdVetUi(){const m=document.querySelector('.modal');const ta=m?.querySelector('#care-handoff-text');if(!ta||!m.querySelector('[data-action=vetSummaryFilter]'))return;
 const r14=m.querySelector('[data-b20-vet=range][data-value="14"]');
 if(r14&&!m.querySelector('[data-b20-vet=range][data-value="30"]')){const r=r14.cloneNode(true);r.dataset.value='30';r.textContent=pdT('近 30 天','Last 30 days');r.removeAttribute('aria-pressed');r14.after(r)}
 const row=m.querySelector('[data-action=shareCareText]')?.parentElement;
 if(row&&!m.querySelector('[data-pd-act=vetPng]')){const b=pdEl('button','button outline wide pd-vet-png');b.type='button';b.dataset.pdAct='vetPng';b.innerHTML=pdIc('camera')+esc(pdT('存成圖片（PNG）','Save as image (PNG)'));row.after(b);
  const p=pdEl('p','smallprint pd-vet-note');p.dataset.pdVetNote='';p.textContent=pdT(PD_VET_NOTE+'。圖片只在這支手機產生，不會上傳。','This only gathers what you logged and gives no medical judgment. The image is made on this phone and is not uploaded.');b.after(p)}}
function pdWrap(ctx,text,maxW){const out=[];for(const raw of String(text).split('\n')){if(!raw){out.push('');continue}let line='';
 for(const ch of Array.from(raw)){if(ctx.measureText(line+ch).width>maxW&&line){out.push(line);line=ch.trim()?ch:''}else line+=ch}out.push(line)}return out}
function pdVetPngDraw(text){const W=1080,P=72,F=34,LH=Math.round(F*1.55),c=document.createElement('canvas'),x=c.getContext('2d');
 const font='"PingFang TC","Noto Sans TC","Microsoft JhengHei",system-ui,sans-serif';x.font=F+'px '+font;
 const pet=currentPet(),title=pdT('看診準備包','Vet visit summary')+(pet?'｜'+pet.name:''),date=localDate();
 let body=String(text).replace(/\s+$/,'');if(!body.includes(PD_VET_NOTE))body+='\n\n'+PD_VET_NOTE;
 const lines=pdWrap(x,body,W-P*2).slice(0,420),H=Math.min(15000,P+96+28+lines.length*LH+P+40);
 c.width=W;c.height=H;x.fillStyle='#fffdf8';x.fillRect(0,0,W,H);x.fillStyle='#416b54';x.fillRect(0,0,W,16);
 x.fillStyle='#1f2b24';x.font='700 46px '+font;x.textBaseline='top';x.fillText(title,P,P-8);x.font=F*.8+'px '+font;x.fillStyle='#5d6b62';x.fillText('PawDays · '+date,P,P+56);
 x.font=F+'px '+font;let y=P+96+28;
 for(const l of lines){x.fillStyle=/^【.*】$/.test(l)?'#2f5a43':l===PD_VET_NOTE?'#5d6b62':'#1f2b24';x.font=(/^【.*】$/.test(l)?'700 ':'')+F+'px '+font;x.fillText(l,P,y);y+=LH;if(y>H-P)break}
 return c}
async function pdVetPng(){const ta=document.querySelector('.modal #care-handoff-text');if(!ta)return;const c=pdVetPngDraw(ta.value);
 const blob=await new Promise(r=>c.toBlob(r,'image/png'));if(!blob)throw Error(pdT('這個瀏覽器無法產生圖片','This browser cannot make the image'));
 const pet=currentPet(),name='PawDays-'+pdT('看診準備包','vet-summary')+'-'+(pet?.name||'')+'-'+localDate()+'.png',f=new File([blob],name,{type:'image/png'});
 if(navigator.canShare?.({files:[f]})){try{await navigator.share({files:[f],title:name});return}catch(e){if(e?.name==='AbortError')return}}
 const u=URL.createObjectURL(blob),a=document.createElement('a');a.href=u;a.download=name;document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(u),4000);toast(pdT('已存成圖片：','Saved image: ')+name)}
document.addEventListener('click',e=>{const b=e.target.closest?.('[data-pd-act=vetPng]');if(!b)return;e.preventDefault();e.stopPropagation();pdVetPng().catch(err=>toast(err.message||String(err)))},true);
{const base=handleAction;handleAction=async function(action,...a){const r=await base.call(this,action,...a);if(action==='vetSummary'||action==='vetSummaryFilter'){try{pdVetUi()}catch(e){/* extra buttons only */}}return r}}
{const base=pdLayout;pdLayout=function(){base();const s=document.getElementById('screen');try{pdFabBind()}catch(e){/* layout only */}
 try{pdVetUi()}catch(e){/* layout only */}}}
(function(){if(document.getElementById('pd-r1b3'))return;const s=document.createElement('style');s.id='pd-r1b3';
 s.textContent=
  ':root:root .pd-fab{transition:transform .2s ease,opacity .2s ease,visibility 0s linear 0s}'+
  ':root:root[data-pd-fab-tuck] .pd-fab{transform:translateY(calc(100% + 32px));opacity:0;pointer-events:none;visibility:hidden;transition:transform .2s ease,opacity .2s ease,visibility 0s linear .2s}'+
  ':root:root[data-pd-fab-tuck][data-pd-fab-keys] .pd-fab{visibility:visible;transition:transform .2s ease,opacity .2s ease,visibility 0s}'+
  /* owner 11/24 20:02: the old round ↑ sat on 「＋記一筆」 and the medication card; re-tapping the current tab already goes to the top */
  ':root:root:root #r29-top,:root:root:root .r29-top,:root:root:root .b19-top,:root:root:root [data-b19-top]{display:none!important}'+
  '@media (prefers-reduced-motion:reduce){:root:root .pd-fab,:root:root[data-pd-fab-tuck] .pd-fab{transition:none}}'+
  '.modal .pd-vet-png{margin-top:var(--pd-gap,8px)!important}.modal .pd-vet-png .pd-ic{margin-right:6px}'+
  '.modal .pd-vet-note{margin:var(--pd-gap,8px) 0 0}';
 document.head.append(s)})();
/* what 「＋記一筆」 rests on. Standard text size: tool tiles, 待吃藥／完成, full-width buttons, the savings percentage and empty-page words keep out
   of its column, so the right end of a button is the button's. Larger text: the words no longer fit beside it, so the page ends above it instead. */
(function(){if(document.getElementById('pd-fab-clear'))return;const s=document.createElement('style');s.id='pd-fab-clear';
 const N='html[data-pd-fab]:not([data-pd-fab-row]) #screen ',E=N.replace('html','html[lang^=en]'),R=':root[data-pd-fab][data-pd-fab-row]';
 s.textContent=
  N+':is(.cl-panel .cl-tools,.pd-group .pd-grid){margin-right:68px;border-right:1px solid var(--cl-div,var(--line))}'+
  N+':is(.med-actions,[data-fund-savings]>.stat){padding-right:44px}'+
  N.trim()+':not([data-focus-tab=gallery])>.empty{padding-left:60px;padding-right:60px}'+
  '@media(min-width:360px){'+N+'.task-entry>.dose-check{margin-right:44px}}'+
  N+':is([data-action=addActivity].wide,.pd-more>.pd-more-sum){width:calc(100% - 68px)}'+
  N+':is([data-action=fundGoal],.ft-manage).wide{width:calc(100% - 48px)}'+
  N+'.two-buttons:has(>[data-action=walkSave]){margin-right:40px}'+
  N.trim()+'>.pd-note{padding-right:62px}'+
  /* English words are wider: on a 320px phone two items wrap to beside the button, on wider phones the pet card's last date column does */
  '@media(max-width:359px){'+E+'.pd-hero-actions{padding-right:45px}'+E+'[data-fund-savings]>.caption{padding-right:44px}'+E+'.walk-circle>.eyeline{padding-left:42px;padding-right:42px}}'+
  '@media(min-width:380px){'+E+'.pet-date-grid{grid-template-columns:repeat(4,auto);justify-content:start;column-gap:6px;padding-right:58px}}'+
  R+' #screen.body-area.body-area{margin-bottom:72px;padding-bottom:24px}'+
  ':root'+R+' .pd-fab{bottom:calc(var(--pd-tab-h,75px) + 8px)}';
 document.head.append(s)})();
/* owner 11/24 20:10 D (accepted plan 0a56942): bottom nav is 首頁／健康／回憶·活動／基金／設定. 回憶 and 活動 share one tab with a
   「回憶｜活動」 switch that remembers the last side; 我的帳號 becomes the 設定 tab. The app's own tab values (diary, gallery, calendar,
   walk, account) are unchanged, so every existing path still lands where it did. Nothing is deleted: moved buttons keep their
   data-action. */
function pdMergedTabs(){return ['diary','gallery','calendar','walk']}
function pdSideKey(){return 'pawdays-merged-side:'+b11Scope()}
function pdSide(){return b11Read(pdSideKey(),null)==='walk'?'walk':'diary'}
function pdSettingsOpen(){return [...document.querySelectorAll('.modal')].some(m=>m.querySelector(':scope>[data-settings-group]'))}
function pdNav(){const bar=document.querySelector('.tabbar');if(!bar)return;
 const q=t=>bar.querySelector(':scope>[data-tab='+t+']'),home=q('home'),health=q('health'),diary=q('diary'),walk=q('walk'),fund=q('fund'),acc=document.getElementById('account-btn');
 if(!home||!health||!diary||!walk||!fund)return;
 if(acc&&acc.parentElement!==bar){const mode=acc.textContent;acc.dataset.pdMode=mode;acc.dataset.noTranslate='';acc.classList.remove('account-ctl');acc.classList.add('pd-set-tab');
  /* render() writes the cloud/local label here every time; keep it as data (the mode banner already says it) and keep the tab label */
  Object.defineProperty(acc,'textContent',{configurable:true,get(){return this.dataset.pdMode||''},set(v){this.dataset.pdMode=v}});
  acc.innerHTML='<span aria-hidden="true">⚙︎</span><small></small>';bar.append(acc)}
 const want=[home,health,diary,fund,acc,walk].filter(Boolean);want.forEach((n,i)=>{if(bar.children[i]!==n)bar.insertBefore(n,bar.children[i]||null)});
 if(!walk.hidden){walk.hidden=true;walk.setAttribute('aria-hidden','true');walk.tabIndex=-1}
 const lab=(b,zh,en)=>{const sm=b?.querySelector('small'),t=pdT(zh,en);if(sm&&sm.textContent!==t)sm.textContent=t};
 lab(diary,'回憶·活動','Memories & Activity');if(acc){lab(acc,'設定','Settings');const a=pdT('設定','Settings');if(acc.getAttribute('aria-label')!==a)acc.setAttribute('aria-label',a)}
 diary.dataset.noTranslate='';
 const merged=pdMergedTabs().includes(meta.tab),setOpen=acc&&pdSettingsOpen(),on=setOpen?acc:merged?diary:q(meta.tab);
 for(const b of [home,health,diary,fund,acc,walk].filter(Boolean)){const s=b===on;if(b.classList.contains('selected')!==s)b.classList.toggle('selected',s);
  if(s&&b.getAttribute('aria-current')!=='page')b.setAttribute('aria-current','page');else if(!s&&b.hasAttribute('aria-current'))b.removeAttribute('aria-current')}
 if(merged){const v=meta.tab==='walk'?'walk':'diary';if(b11Read(pdSideKey(),null)!==v)b11Write(pdSideKey(),v)}}
/* the 回憶·活動 tab opens the side used last; tapping it again while on that tab stays on the same side and goes to the top */
document.addEventListener('click',e=>{const b=e.target.closest?.('.tabbar>[data-tab=diary]');if(!b)return;
 const go=meta.tab==='walk'?'walk':pdMergedTabs().includes(meta.tab)?null:pdSide();
 if(go==='walk'){e.preventDefault();e.stopImmediatePropagation();document.querySelector('.tabbar>[data-tab=walk]')?.click()}},true);
function pdRelay(box){const tiles=[...box.querySelectorAll(':scope>.cl-tile,:scope>button')].filter(b=>!b.hidden&&!(b.classList.contains('pd-tier-x')&&b.closest('.pd-tiered:not([data-pd-open])'))).map((b,i)=>[Number(b.style.order||0),i,b]).sort((a,b)=>a[0]-b[0]||a[1]-b[1]).map(x=>x[2]);if(!tiles.length)return;
 box.classList.add('pd-relaid');box.dataset.n=String(tiles.length);let i=0;for(const per of pdRows(tiles.length))for(let k=0;k<per;k++){const t=tiles[i++];const v='span '+(6/per);if(t.style.gridColumn!==v)t.style.gridColumn=v}}
const PD_MORE_OPEN=new Set();
function pdMore(s,side){const p=s.querySelector(':scope>[data-r18-panel]');if(!p||p.closest('.pd-more'))return;
 const d=pdEl('details','pd-more');d.dataset.pdMore=side;d.open=PD_MORE_OPEN.has(side);
 const sm=pdEl('summary','pd-more-sum');sm.textContent=pdT('更多工具','More tools');d.append(sm);p.before(d);d.append(p);
 d.addEventListener('toggle',()=>{if(d.open)PD_MORE_OPEN.add(side);else PD_MORE_OPEN.delete(side)})}
function pdMergedPage(s){if(!pdMergedTabs().includes(meta.tab))return;const head=s.querySelector(':scope>.heading');
 if(head&&!s.querySelector(':scope>.pd-side')){const w=pdEl('div','segmented pd-side');w.setAttribute('role','group');w.setAttribute('aria-label',pdT('回憶或活動','Memories or activity'));
  const side=meta.tab==='walk'?'walk':'diary';
  for(const [k,zh,en] of [['diary','回憶','Memories'],['walk','活動','Activity']]){const b=pdEl('button');b.type='button';b.dataset.tab=k;b.dataset.pdSide=k;b.dataset.noTranslate='';b.textContent=pdT(zh,en);b.setAttribute('aria-pressed',String(k===side));w.append(b)}
  head.after(w)}
 if(meta.tab==='diary'){
  const find=s.querySelector(':scope>[data-action=recordSearch],:scope>.pd-pair>[data-action=recordSearch]');
  if(find&&head&&find.parentElement!==head){const lbl=find.textContent.replace(/^[^\p{L}]+/u,'').trim()||pdT('搜尋所有紀錄','Search all records');find.className='pd-head-search';find.setAttribute('aria-label',lbl);find.title=lbl;find.innerHTML='<span aria-hidden="true">⌕</span>';head.classList.add('pd-head-has');head.append(find)}
  s.querySelector(':scope>.pd-pair')?.replaceWith(...s.querySelector(':scope>.pd-pair').children);
  s.querySelectorAll(':scope>section').forEach(x=>{if(x.querySelector('[data-action=anniversaryToggle]'))x.remove()});
  const p=s.querySelector(':scope>[data-r18-panel]');if(p){p.querySelector('[data-action=r17Moods]')?.remove();p.querySelector('[data-action=r18Notes]')?.remove();const box=p.querySelector('.cl-tools');if(box)pdRelay(box)}
  pdMore(s,'diary')}
 if(meta.tab==='calendar'&&!s.querySelector('[data-pd-cal-moods]')){const nav=s.querySelector(':scope>.memory-nav');
  if(nav){const w=pdEl('div','pd-cal-tools');w.dataset.pdCalMoods='';const b=pdEl('button','button outline wide');b.type='button';b.dataset.action='r17Moods';b.textContent='😊 '+pdT('心情月曆','Mood calendar');w.append(b);nav.after(w)}}
 if(meta.tab==='walk'){
  const p=s.querySelector(':scope>[data-r18-panel]');if(p){p.querySelector('[data-action=r18Timer]')?.remove();const box=p.querySelector('.cl-tools');if(box)pdRelay(box)}
  pdMore(s,'walk');
  const ip=s.querySelector(':scope>.insight-panel');if(ip&&!s.querySelector(':scope>.pd-stats')){const c=pdEl('section','cl-panel pd-stats');c.dataset.pdStats='';c.setAttribute('aria-label',pdT('活動統計','Activity stats'));
   const t=pdEl('div','cl-panel-title');t.textContent=pdT('活動統計','Activity stats');ip.before(c);c.append(t,ip);
   const g=s.querySelector(':scope>.grid2');if(g)c.append(g);const per=s.querySelector('[data-action=activityPeriod]');if(per){per.classList.add('pd-stats-link');c.append(per)}}}}
/* 照護計時 now sits on the health page next to 呼吸與計時 */
function pdHealthTimer(s){if(meta.tab!=='health')return;const br=s.querySelector('[data-r18-panel] [data-action=r17Breath]');if(!br)return;
 if(!s.querySelector('[data-r18-panel] [data-action=r18Timer]')){const b=pdEl('button','button outline cl-tile');b.type='button';b.dataset.clTile='';b.dataset.action='r18Timer';b.innerHTML='<span class="cl-ic" aria-hidden="true">⏲️</span>'+esc(pdT('照護計時','Care timer'));br.after(b)}
 pdRelay(br.parentElement)}
/* 記事本 joins the home 備忘／重要提醒 strip (above the pet card) */
function pdHomeNotes(s){if(meta.tab!=='home'||!s.querySelector(':scope>.pet-overview')&&!s.querySelector(':scope>.pd-home-off>.pet-overview'))return;
 if(s.querySelector('[data-pd-notes]'))return;const w=pdEl('div','pd-notes-row');w.dataset.pdNotes='';w.dataset.pdBlk='pins';
 const b=pdEl('button','mini-link');b.type='button';b.dataset.action='r18Notes';b.textContent='📝 '+pdT('記事本與備忘','Notes & memos');w.append(b);
 const pet=s.querySelector(':scope>.pet-overview');(pet||s.firstChild)?.before?.(w)}
/* 設定: 紀念日倒數與提醒 and 記事本 live here now */
function pdSettingsExtras(m){if(!m.querySelector(':scope>[data-settings-group]'))return;const first=m.querySelectorAll(':scope>[data-settings-group]')[1];if(!first)return;
 let a=m.querySelector('[data-pd-anniv]');if(!a){const h=pdEl('h3','settings-group');h.dataset.settingsGroup='';h.dataset.pdAnnivHead='';h.textContent=pdT('紀念日與記事本','Anniversaries & notes');a=pdEl('div','pd-anniv');a.dataset.pdAnniv='';
  const n=pdEl('button','button outline wide');n.type='button';n.dataset.action='r18Notes';n.dataset.pdSetNotes='';n.textContent='📝 '+pdT('記事本與備忘','Notes & memos');first.before(h,a,n)}
 const html=currentPet()?anniversaries():'';if(a.dataset.pdHtml!==html){a.dataset.pdHtml=html;a.innerHTML=html}}
{let q=false;const run=()=>{q=false;try{pdNav()}catch(e){/* layout only */}const s=document.querySelector('#screen');
 if(s){try{pdMergedPage(s)}catch(e){/* layout only */}try{pdHealthTimer(s)}catch(e){/* layout only */}}
 for(const m of document.querySelectorAll('.modal'))try{pdSettingsExtras(m)}catch(e){/* layout only */}};
 new MutationObserver(()=>{if(!q){q=true;queueMicrotask(run)}}).observe(document.body,{childList:true,subtree:true});run()}
(()=>{const s=document.createElement('style');s.textContent=
 ':root .tabbar>[data-tab=walk][hidden]{display:none!important}'+
 '.pd-side{display:grid;grid-template-columns:1fr 1fr;margin:0 0 var(--pd-gap,12px)}.pd-side>button{min-height:44px}'+
 '.heading.pd-head-has{position:relative;padding-right:52px}'+
 '.pd-head-search{position:absolute;right:0;top:50%;transform:translateY(-50%);width:44px;height:44px;border-radius:50%;border:1px solid color-mix(in srgb,var(--ink,#1f2a22) 62%,transparent);background:var(--paper,#fff);color:var(--ink,#1f2a22);font-size:1.25rem;display:grid;place-items:center;cursor:pointer}'+
 '.pd-more{margin:0 0 var(--pd-gap,12px)}.pd-more>.pd-more-sum{min-height:44px;display:flex;align-items:center;gap:8px;padding:0 4px;font-weight:700;cursor:pointer;list-style:none}'+
 '.pd-more>.pd-more-sum::-webkit-details-marker{display:none}.pd-more>.pd-more-sum::before{content:"›";display:inline-block;transition:transform .15s}.pd-more[open]>.pd-more-sum::before{transform:rotate(90deg)}'+
 ':root .cl-tools.pd-relaid{grid-template-columns:repeat(6,minmax(0,1fr))}'+
 '.pd-cal-tools{margin:0 0 var(--pd-gap,12px)}'+
 '.pd-stats{margin:0 0 var(--pd-gap,12px)}.pd-stats>.insight-panel{margin:0;border:0;box-shadow:none}.pd-stats>.grid2{margin:8px 12px!important}.pd-stats>.pd-stats-link{display:block;margin:0 12px 12px auto;min-height:44px}'+
 '.pd-anniv .section-row>h3{position:absolute;width:1px;height:1px;overflow:hidden;clip-path:inset(50%)}.pd-anniv .section-row{justify-content:flex-end}'+
 '.pd-notes-row{display:flex;justify-content:flex-end;margin:0 0 8px}.pd-notes-row>.mini-link{min-height:44px}'+
 'svg.weight-svg[data-pd-one][hidden]{display:none!important}.pd-opt{font-weight:400;color:var(--muted,#6b6b6b);font-size:.92em}.pd-ferr{margin:4px 0 0;font-size:14px;line-height:1.4;color:var(--error-ink,#813f29)}.pd-ferr::before{content:"⚠ "}'+
 '@media (prefers-reduced-motion:reduce){.pd-more>.pd-more-sum::before{transition:none}}';
 document.head.append(s)})();
/* ======================= Round 2 batch 1 (2026-11-25) =======================
   #18 異常快記: pick what happened first; the matching observation sheet opens with that choice already ticked
       (the owner still checks the time and taps 儲存 — nothing is saved on their behalf).
   #19 帶入上次: a new routine of the same kind, or a medicine used before, can start from the last settings
       (names, times, cycle — never dates, and only what the owner typed themselves).
   #22 after a walk or play is saved, an inline strip offers 便便／尿尿 (opens the record sheet; never writes by itself).
   #12 健康小工具 shows its 3 most-used tools; the rest fold behind 「更多工具」. Nothing is removed. */
const PD_ABN=[['vomit','嘔吐','Vomiting','vomit','vomit','happened'],['soft','軟便','Soft stool','elimination','stool','soft'],
 ['liquid','拉肚子（水狀）','Diarrhea','elimination','stool','liquid'],['tired','精神不好','Low energy','vomit','energy','tired'],
 ['nowater','不太喝水','Not drinking much','diet','water','less'],['pee','尿尿跟平常不一樣','Peeing differently','elimination','urine','']];
function pdAbnSheet(){modal(pdT('異常快記','Something’s off'),'<p class="caption">'+esc(pdT('先選發生了什麼，下一步確認時間就能存下；外觀和備註之後再補也可以。這裡只做紀錄，不做判斷。','Pick what happened, then check the time and save. Details can wait. This only keeps a record; it does not assess anything.'))+'</p>'+
 '<div class="pd-abn" role="list">'+PD_ABN.map(([k,zh,en])=>'<button type="button" role="listitem" class="button outline wide" data-pd-act="abnPick" data-pd-id="'+k+'">'+esc(pdT(zh,en))+'</button>').join('')+'</div>'+
 '<button type="button" class="mini-link" data-pd-act="abnPick" data-pd-id="other">'+esc(pdT('其他狀況：直接開嘔吐｜異常紀錄','Something else: open the vomit / other record'))+'</button>')}
async function pdAbnPick(k){const t=PD_ABN.find(x=>x[0]===k);close();await handleAction('observationGroup',t?t[3]:'vomit');if(!t)return;
 const f=document.querySelector('.modal form[data-form=observationBatch]');if(!f)return;const row=f.querySelector('[data-batch-row="'+t[4]+'"]');if(!row)return;
 const r=t[5]&&row.querySelector('input[name="st_'+t[4]+'"][value="'+t[5]+'"]');if(r){r.checked=true;r.dispatchEvent(new Event('change',{bubbles:true}))}
 const more=row.querySelector('details.batch-more');if(more)more.open=true;(r||row.querySelector('input'))?.focus?.()}
function pdLastRoutine(m){const f=m.querySelector('form[data-form=routine]:not([data-id])');if(!f||f.querySelector('[data-pd-last]'))return;
 const kind=f.elements.kind?.value,p=currentPet();if(!kind||!p)return;
 const by=(a,b)=>String(b.updated_at||b.created_at||'').localeCompare(String(a.updated_at||a.created_at||''));
 const rows=(meta.state.care_routines||[]).filter(r=>r.kind===kind&&!r.deleted_at),last=rows.filter(r=>r.pet_id===p.id).sort(by)[0]||rows.sort(by)[0];if(!last)return;
 const b=pdEl('button','mini-link');b.type='button';b.dataset.pdLast='routine';b.dataset.pdAct='routineLast';b.dataset.pdId=last.id;
 b.textContent='↺ '+pdT('帶入上次的「'+last.title+'」設定','Use the settings from “'+last.title+'”');f.prepend(b)}
function pdSet(f,name,v){const el=f.elements[name];if(!el||v==null)return;el.value=String(v);el.dispatchEvent(new Event('input',{bubbles:true}));el.dispatchEvent(new Event('change',{bubbles:true}))}
function pdRoutineLast(id){const f=document.querySelector('.modal form[data-form=routine]:not([data-id])'),r=(meta.state.care_routines||[]).find(x=>x.id===id);if(!f||!r)return;
 pdSet(f,'title',r.title);pdSet(f,'repeat_every',r.repeat_every);pdSet(f,'repeat_unit',r.repeat_unit);pdSet(f,'repeat_times',r.repeat_times||1);pdSet(f,'anchor',r.anchor);
 if(r.reminder_time)pdSet(f,'reminder_time',String(r.reminder_time).slice(0,5));toast(pdT('已帶入上次的設定，日期請再確認','Last settings filled in; check the date'))}
function pdLastMed(m){const f=m.querySelector('form[data-form=medication]');if(!f||f.querySelector('[data-pd-last]'))return;const p=currentPet();if(!p)return;
 const seen=new Set(),list=(meta.state.medications||[]).filter(x=>x.pet_id===p.id&&!x.deleted_at).sort((a,b)=>String(b.created_at||'').localeCompare(String(a.created_at||'')))
  .filter(x=>{const k=String(x.name||'').trim();if(!k||seen.has(k))return false;seen.add(k);return true}).slice(0,3);if(!list.length)return;
 const w=pdEl('div','pd-last-row');w.dataset.pdLast='med';w.setAttribute('role','group');w.setAttribute('aria-label',pdT('帶入之前用過的藥','Start from a medicine used before'));
 w.append(pdEl('span','caption',esc(pdT('↺ 帶入之前用過的：','↺ Start from one used before:'))));
 for(const x of list){const b=pdEl('button','mini-link');b.type='button';b.dataset.pdAct='medLast';b.dataset.pdId=x.id;b.textContent=x.name;w.append(b)}f.prepend(w)}
function pdMedLast(id){const f=document.querySelector('.modal form[data-form=medication]'),x=(meta.state.medications||[]).find(r=>r.id===id);if(!f||!x)return;
 pdSet(f,'name',x.name);if(f.elements.dose)pdSet(f,'dose',x.dose||'');const t=medTimes(x);pdSet(f,'reminder_time',t[0]||'');if(f.elements.time2)pdSet(f,'time2',t[1]||'');if(f.elements.time3)pdSet(f,'time3',t[2]||'');
 const sel=f.elements.repeat_kind;if(sel&&!x.dose_pattern){pdSet(f,'repeat_kind',medRepeat(x));if(medRepeat(x)==='every_n_days')pdSet(f,'repeat_interval',x.repeat_interval);
  const wd=medWeekdays(x);f.querySelectorAll('input[name=weekday]').forEach(c=>{c.checked=wd.includes(Number(c.value))})}
 toast(pdT('已帶入「'+x.name+'」，開始日期請再確認','“'+x.name+'” filled in; check the start date'))}
let PD_WALK_JUST=null;
{const base=saveCurrentWalk;saveCurrentWalk=async function(...a){const id=meta.walkScope?.id,had=(meta.state.walk_sessions||[]).some(r=>r.id===id);const r=await base.apply(this,a);
 try{const row=(meta.state.walk_sessions||[]).find(x=>x.id===id);if(row&&!had){PD_WALK_JUST={id,petId:row.pet_id,type:row.activity_type,at:Date.now()};if(meta.tab==='walk')render()}}catch(e){/* layout only */}return r}}
function pdWalkObs(s){const old=s.querySelector(':scope>[data-pd-walk-obs]'),j=PD_WALK_JUST,p=currentPet();
 const live=j&&p&&j.petId===p.id&&Date.now()-j.at<30*60e3&&meta.tab==='walk';if(!live){old?.remove();if(j&&(!p||j.petId!==p.id||Date.now()-j.at>=30*60e3))PD_WALK_JUST=null;return}if(old)return;
 const w=pdEl('div','pd-walk-obs');w.dataset.pdWalkObs='';w.setAttribute('role','group');w.setAttribute('aria-label',pdT('順手記錄排便尿尿','Log potty too'));
 w.innerHTML='<span>'+esc(pdT((j.type==='play'?'剛玩完':'剛散步回來')+'，順手記錄：',(j.type==='play'?'Play saved':'Walk saved')+' — also log:'))+'</span>'+
  '<button type="button" class="button outline" data-pd-act="walkObs" data-pd-id="elimination">'+esc(pdT('💩 便便／💧 尿尿','💩 Poo / 💧 Pee'))+'</button>'+
  '<button type="button" class="mini-link" data-pd-act="walkObsNo">'+esc(pdT('不用了','No thanks'))+'</button>';
 const anchor=s.querySelector(':scope>.pd-side')||s.querySelector(':scope>.heading');if(anchor)anchor.after(w);else s.prepend(w)}
const PD_TIER={health:['r17Hold','r17Contacts','r17Breath']};const PD_TIER_OPEN=new Set();
function pdTier(s){const keep=PD_TIER[meta.tab];if(!keep)return;const p=s.querySelector(':scope>[data-r18-panel]');const box=p?.querySelector('.cl-tools');if(!box||p.closest('.pd-more'))return;
 const tiles=[...box.querySelectorAll(':scope>button[data-action]')];if(tiles.length<=keep.length+1)return;
 const key=meta.tab;let extra=0;for(const b of tiles){const k=keep.indexOf(b.dataset.action);b.style.order=k<0?'':String(k-10);const x=k<0;if(x)extra++;b.classList.toggle('pd-tier-x',x)}
 p.classList.add('pd-tiered');p.toggleAttribute('data-pd-open',PD_TIER_OPEN.has(key));
 let t=p.querySelector(':scope>[data-pd-tier]');if(!t){t=pdEl('button','mini-link pd-tier-more');t.type='button';t.dataset.pdTier=key;p.append(t)}
 const open=PD_TIER_OPEN.has(key);pdRelay(box);t.setAttribute('aria-expanded',String(open));const txt=open?pdT('收起','Show fewer'):pdT('更多工具（'+extra+'）','More tools ('+extra+')');if(t.textContent!==txt)t.textContent=txt}
document.addEventListener('click',e=>{const t=e.target.closest?.('[data-pd-tier]');if(!t)return;e.preventDefault();const k=t.dataset.pdTier;if(PD_TIER_OPEN.has(k))PD_TIER_OPEN.delete(k);else PD_TIER_OPEN.add(k);
 const s=document.getElementById('screen');if(s)pdTier(s);if(PD_TIER_OPEN.has(k))s?.querySelector('.pd-tier-x')?.focus()});
{const base=pdAct;pdAct=async function(a,id){
 if(a==='abnormal'){if(document.querySelector('.modal [data-pd-act=abnormal]'))close();return pdAbnSheet()}
 if(a==='abnPick')return pdAbnPick(id);if(a==='routineLast')return pdRoutineLast(id);if(a==='medLast')return pdMedLast(id);
 if(a==='walkObs'){PD_WALK_JUST=null;document.querySelector('[data-pd-walk-obs]')?.remove();return handleAction('observationGroup',id||'elimination')}
 if(a==='walkObsNo'){PD_WALK_JUST=null;document.querySelector('[data-pd-walk-obs]')?.remove();return}
 return base.call(this,a,id)}}
{let q=false;const run=()=>{q=false;const s=document.getElementById('screen');if(s){try{pdWalkObs(s)}catch(e){/* layout only */}try{pdTier(s)}catch(e){/* layout only */}}
 for(const m of document.querySelectorAll('.modal')){try{pdLastRoutine(m)}catch(e){/* layout only */}try{pdLastMed(m)}catch(e){/* layout only */}}};
 new MutationObserver(()=>{if(!q){q=true;queueMicrotask(run)}}).observe(document.body,{childList:true,subtree:true});run()}
(()=>{const s=document.createElement('style');s.textContent=
 '.pd-abn{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px;margin:8px 0 12px}.pd-abn>button{white-space:normal;overflow-wrap:anywhere;text-align:center;line-height:1.25}.pd-abn>button{min-height:48px;justify-content:flex-start}'+
 '.pd-last-row{display:flex;flex-wrap:wrap;align-items:center;gap:4px 12px;margin:0 0 12px}.pd-last-row>.mini-link,form>[data-pd-last=routine]{min-height:44px}form>[data-pd-last=routine]{display:inline-flex;align-items:center;margin:0 0 8px}'+
 '.pd-walk-obs{display:flex;flex-wrap:wrap;align-items:center;gap:8px 12px;margin:0 0 var(--pd-gap,12px);padding:12px 16px;border-radius:16px;background:color-mix(in srgb,var(--accent,#6f8f72) 12%,var(--paper,#fff));border:1px solid color-mix(in srgb,var(--accent,#6f8f72) 35%,transparent)}'+
 '.pd-walk-obs>span{flex:1 1 100%;font-weight:600}.pd-walk-obs>.button{min-height:44px}.pd-walk-obs>.mini-link{min-height:44px}'+
 ':root:root:root .pd-tiered:not([data-pd-open]) .pd-tier-x{display:none!important}.pd-tier-more{min-height:44px;margin:8px 12px 8px}';
 document.head.append(s)})();
/* 第 2 輪第 2 批 (owner 5-round program, 2026-11-25): 320px fixes, compact 下次回診, settings rhythm, number-field guard,
   暫停開關 state text, search on health and in settings, 距離上次排泄, 看診準備包「只列和平常不同」, 例行照護「複製到其他毛孩」,
   and one 「最近用過」 row in the medicine sheet instead of two. Fake data only; nothing is written without the owner tapping save. */
const PD_OBS_DIFF={appetite:['left','refused'],water:['less','more','none'],stool:['soft','liquid','hard','none'],urine:['less','more','none'],vomit:['happened'],energy:['tired']};
function pdAgo(iso){const ms=Date.now()-Date.parse(iso);if(!(ms>=0))return '';const m=Math.floor(ms/60000);if(m<60)return pdT(Math.max(1,m)+' 分鐘前',Math.max(1,m)+' min ago');const h=Math.floor(m/60);if(h<24)return pdT(h+' 小時前',h+' h ago');const d=Math.floor(h/24);return pdT(d+' 天前',d===1?'1 day ago':d+' days ago')}
/* C200-121: English names match the rest of the app (Poop / Pee, not Stool / Urine) and days are spelled out ("2 days ago"). */
function pdLastOf(kind){return observationRows(kind,currentPet()).find(r=>!['none','unobserved','unknown'].includes(r.status))||null}
/* 21: how long since the last 便便／尿尿 — shown only, never a reminder */
function pdSinceText(){const st=pdLastOf('stool'),ur=pdLastOf('urine'),parts=[];if(st)parts.push(pdT('便便 ','Poop ')+pdAgo(st.occurred_at));if(ur)parts.push(pdT('尿尿 ','Pee ')+pdAgo(ur.occurred_at));return parts.length?pdT('上次：','Last: ')+parts.join(pdT('・',' · ')):''}
function pdSince(root){for(const t of root.querySelectorAll('.observation-group.elimination,[data-pd-stat=elim]')){const txt=pdSinceText();let el=t.querySelector(':scope>[data-pd-since]');
 const lb=t.getAttribute('aria-label');if(lb!=null){if(t.dataset.pdBaseLabel==null||t.dataset.pdLastLabel!==lb)t.dataset.pdBaseLabel=lb;const bl=t.dataset.pdBaseLabel,mm=/：|: /.exec(bl),i=mm?mm.index:-1;t.setAttribute('aria-label',txt&&i>0?bl.slice(0,i)+' '+txt+mm[0]+bl.slice(i+mm[0].length):bl);t.dataset.pdLastLabel=t.getAttribute('aria-label')}/* C200-013: the spoken name includes the 上次 line shown on the button */
 if(!txt){el?.remove();continue}if(!el){el=pdEl('small','pd-since');el.dataset.pdSince='';t.append(el)}if(el.textContent!==txt)el.textContent=txt}}
/* 14: the 暫停 switch says what state it is in */
function pdPauseState(m){for(const c of m.querySelectorAll('label.reminder-toggle input[name=paused]')){const l=c.closest('label');let st=l.querySelector(':scope>[data-pd-sw]');
 if(!st){st=pdEl('small','pd-sw-state');st.dataset.pdSw='';st.setAttribute('aria-hidden','true');c.before(st);c.addEventListener('change',()=>pdPauseState(m))}
 const txt=c.checked?pdT('已暫停','Paused'):pdT('提醒中','Active');if(st.textContent!==txt)st.textContent=txt;l.toggleAttribute('data-pd-paused',c.checked)}}
/* 11: number fields keep their checks, but a scroll wheel or an «e» can no longer change them by accident (fund sheets are Codex's) */
document.addEventListener('wheel',e=>{const t=e.target;if(t?.matches?.('input[type=number]')&&document.activeElement===t&&!t.closest('form[data-form^=fund],[data-fund-sheet]'))t.blur()},{passive:true,capture:true});
document.addEventListener('keydown',e=>{const t=e.target;if(t?.matches?.('input[type=number]')&&!t.closest('form[data-form^=fund],[data-fund-sheet]')&&/^[eE+]$/.test(e.key))e.preventDefault()},true);
/* 15: search is reachable from 健康 and from 設定, not only from 回憶 */
function pdHealthSearch(s){if(meta.tab!=='health'||s.querySelector('[data-pd-hsearch]'))return;const head=s.querySelector(':scope>.heading');if(!head)return;
 const b=pdEl('button','pd-head-search');b.type='button';b.dataset.action='recordSearch';b.dataset.pdHsearch='';const l=pdT('搜尋所有紀錄','Search all records');b.setAttribute('aria-label',l);b.title=l;b.innerHTML='<span aria-hidden="true">⌕</span>';head.classList.add('pd-head-has');head.append(b)}
function pdSettingsSearch(m){if(!m.querySelector(':scope>[data-settings-group]')||m.querySelector('[data-pd-set-search]'))return;const n=m.querySelector('[data-pd-set-notes]');if(!n)return;
 const b=pdEl('button','button outline wide');b.type='button';b.dataset.action='recordSearch';b.dataset.pdSetSearch='';b.textContent='⌕ '+pdT('搜尋所有紀錄','Search all records');n.after(b)}
/* medicine sheet: one row of medicines used before. The existing 「最近」 chips stay; tapping one now also brings back the
   amount, times and how often (start date stays today), so the separate 「帶入之前用過的」 row is no longer needed */
function pdMedRecent(m){const f=m.querySelector('form[data-form=medication]');if(!f)return;const rc=f.querySelector('[data-recent-for=name] [data-recent-value]');const own=f.querySelector(':scope>[data-pd-last=med]');
 if(rc&&own)own.hidden=true;if(rc&&!f.dataset.pdRecentWired){f.dataset.pdRecentWired='1';f.addEventListener('click',e=>{const c=e.target.closest?.('[data-recent-for=name] [data-recent-value]');if(!c)return;
  const p=currentPet(),x=(meta.state.medications||[]).filter(r=>r.pet_id===p?.id&&!r.deleted_at&&String(r.name||'').trim()===c.dataset.recentValue).sort((a,b)=>String(b.created_at||'').localeCompare(String(a.created_at||'')))[0];
  if(x)setTimeout(()=>{try{pdMedLast(x.id)}catch(err){/* name already filled by the chip */}},0)})}}
/* 22: 看診準備包 —「只列和平常不同的觀察」 lists each such observation with its time; untick to restore the full summary */
function pdVetDiffLines(from,to){const p=currentPet(),md=d=>Number(d.slice(5,7))+'/'+Number(d.slice(8,10));
 const rows=activeRecords('health_observations').filter(r=>r.pet_id===p?.id&&PD_OBS_DIFF[r.kind]?.includes(r.status)&&r.occurred_on>=from&&r.occurred_on<=to).sort((a,b)=>Date.parse(a.occurred_at)-Date.parse(b.occurred_at));
 const out=['【和平常不同的觀察（'+md(from)+'–'+md(to)+'）】'];if(!rows.length)out.push('這段期間沒有記錄到和平常不同的觀察（沒有記錄不代表正常）。');
 for(const r of rows)out.push('• '+md(r.occurred_on)+' '+observationTime(r)+' '+OBSERVATIONS[r.kind].label+'：'+observationStatus(r)+(r.event_count?'（'+r.event_count+' 次）':''));return out}
function pdVetDiff(m){const ta=m.querySelector('#care-handoff-text');if(!ta||!m.querySelector('[data-action=vetSummaryFilter]')||m.querySelector('[data-pd-vdiff]'))return;
 const l=pdEl('label','pd-vdiff');l.dataset.pdVdiff='';l.innerHTML='<input type="checkbox" name="pd_vet_diff"> <span>'+esc(pdT('只列和平常不同的觀察（嘔吐、軟便、精神不好…）','Only observations that differed from usual'))+'</span>';ta.before(l);
 const cb=l.querySelector('input');cb.addEventListener('change',()=>{const v=ta.value;
  if(cb.checked){const L=v.split('\n'),i=L.findIndex(x=>/^【最近 \d+ 天日常觀察/.test(x));if(i<0)return;let j=i+1;while(j<L.length&&L[j].trim())j++;
   const n=Number(L[i].match(/最近 (\d+) 天/)[1]),to=m.querySelector('#vet-to')?.value||localDate(),from=addDays(to,-(n-1));
   ta.dataset.pdOrig=L.slice(i,j).join('\n');const rep=pdVetDiffLines(from,to);ta.dataset.pdDiff=rep.join('\n');ta.value=[...L.slice(0,i),...rep,...L.slice(j)].join('\n')}
  else if(ta.dataset.pdDiff&&v.includes(ta.dataset.pdDiff)){ta.value=v.replace(ta.dataset.pdDiff,ta.dataset.pdOrig||'');delete ta.dataset.pdDiff}
  ta.dispatchEvent(new Event('input',{bubbles:true}))})}
/* 23: copy one care routine to other pets — preview first, completions are not copied, same-name routines are skipped */
function pdCopyBtn(m){const f=m.querySelector('form[data-form=routine][data-id]');if(!f||f.querySelector('[data-pd-copy]'))return;const others=meta.state.pets.filter(x=>x.id!==currentPet()?.id&&!isMemorialPet(x)&&!pdIsArchived(x));if(!others.length)return;
 const b=pdEl('button','mini-link pd-copy');b.type='button';b.dataset.pdAct='routineCopy';b.dataset.pdId=f.dataset.id;b.dataset.pdCopy='';b.textContent='⧉ '+pdT('複製到其他毛孩','Copy to another pet');
 const sub=f.querySelector('.sheet-actions,.two-buttons,button[type=submit]');(sub?.closest('.sheet-actions,.two-buttons')||sub)?.before(b)}
function pdCopyKeys(r){const k=['schedule_anchor_on','kind','title','repeat_unit','repeat_every','anchor','next_due_on','repeat_times','end_on','reminder_time','paused','note'];const o={};for(const x of k)o[x]=r[x]??null;o.completion_log=null;o.last_done_on=null;o.paused=!!r.paused;o.note=r.note||'';o.reminder_time=r.reminder_time||'';return o}
function pdRoutineCopy(id){const r=(meta.state.care_routines||[]).find(x=>x.id===id);if(!r)return;const from=currentPet();
 const others=meta.state.pets.filter(x=>x.id!==from?.id&&!isMemorialPet(x)&&!pdIsArchived(x)),dup=p=>(meta.state.care_routines||[]).some(x=>x.pet_id===p.id&&!x.deleted_at&&x.kind===r.kind&&String(x.title).trim()===String(r.title).trim());
 modal(pdT('複製到其他毛孩','Copy to another pet'),'<form data-form="pdRoutineCopy" data-pd-copy-id="'+esc(id)+'"><p class="caption">'+esc(pdT('會替勾選的毛孩各建立一筆相同設定的照護；完成紀錄不會複製，日期請再確認。','Each ticked pet gets the same schedule; past completions are not copied. Check the dates.'))+'</p>'+
  '<div class="pd-copy-preview" role="note"><strong>'+esc(r.title)+'</strong><span>'+esc(routineEveryText(r))+'</span><span>'+esc(pdT('下次 ','Next ')+mdText(r.next_due_on))+'</span></div>'+
  '<fieldset class="pd-copy-pets"><legend>'+esc(pdT('複製給','Copy to'))+'</legend>'+others.map(p=>'<label class="pd-copy-pet"><input type="checkbox" name="pd_pet" value="'+esc(p.id)+'"'+(dup(p)?' disabled':'')+'> <span>'+esc(p.name)+(dup(p)?'<small>'+esc(pdT('（已有同名照護，略過）','(already has it)'))+'</small>':'')+'</span></label>').join('')+'</fieldset>'+
  '<button type="button" class="button wide" data-pd-act="routineCopyGo" data-pd-id="'+esc(id)+'" disabled>'+esc(pdT('建立','Create'))+'</button></form>');
 const f=document.querySelector('.modal form[data-form=pdRoutineCopy]'),go=f?.querySelector('[data-pd-act=routineCopyGo]');
 f?.addEventListener('change',()=>{const n=f.querySelectorAll('input[name=pd_pet]:checked').length;go.disabled=!n;go.textContent=n?pdT('建立 '+n+' 筆','Create '+n):pdT('建立','Create')})}
async function pdRoutineCopyGo(id){const f=document.querySelector('.modal form[data-form=pdRoutineCopy]'),r=(meta.state.care_routines||[]).find(x=>x.id===id);if(!f||!r)return;
 if(!routinesReady())return toast(pdT('雲端例行照護尚待資料庫升級開通','Cloud routines are not available yet'));
 const ids=[...f.querySelectorAll('input[name=pd_pet]:checked')].map(c=>c.value).filter(pid=>meta.state.pets.some(p=>p.id===pid));if(!ids.length)return;
 const owner=meta.user?.id,base=pdCopyKeys(r);let n=0;
 try{for(const pid of ids){await write('care_routines',{pet_id:pid,...base,...(owner?{owner_id:owner}:{})});n++}}
 catch(e){toast((n?pdT('已建立 '+n+' 筆，其餘失敗：','Created '+n+'; then failed: '):'')+(e?.message||e));return}
 await afterWrite(pdT('已複製到 '+n+' 隻毛孩','Copied to '+n+' pet'+(n>1?'s':'')))}
{const base=pdAct;pdAct=async function(a,id){if(a==='routineCopy')return pdRoutineCopy(id);if(a==='routineCopyGo')return pdRoutineCopyGo(id);return base.call(this,a,id)}}
{let q=false;const run=()=>{q=false;const s=document.getElementById('screen');if(s){try{pdSince(s)}catch(e){/* layout only */}try{pdHealthSearch(s)}catch(e){/* layout only */}}
 for(const m of document.querySelectorAll('.modal')){for(const fn of [pdPauseState,pdSettingsSearch,pdMedRecent,pdVetDiff,pdCopyBtn,pdSince])try{fn(m)}catch(e){/* layout only */}}};
 new MutationObserver(()=>{if(!q){q=true;queueMicrotask(run)}}).observe(document.body,{childList:true,subtree:true});run()}
(()=>{const s=document.createElement('style');s.textContent=
 /* 3: 320px — mood and preset chips never break a two-character word, medicine times wrap into rows, date chips stay 44px wide */
 '.b19-moods .b19-seg-btn{white-space:nowrap;gap:4px;padding-inline:6px}.b19-moods .b19-seg-btn .pd-chip-sm{flex:none}'+
 '.routine-presets .chip-tag{white-space:nowrap}'+
 '@media(max-width:359px){.b19-moods .b19-seg-btn{flex-basis:calc(50% - 4px)!important}.time-row{display:grid!important;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px}.time-row>.time-input{min-width:0;width:100%}}'+
 '.r29-quick>button{min-width:min(44px,100%)}'+
 '.recent-chips [data-recent-value]{display:inline-flex;align-items:center;justify-content:center}'+
 /* 5: 下次回診 on Home is a compact card, so it and the pinned notes do not stack into a tall block */
 '#screen>.visit-card{padding:12px 16px;gap:8px}#screen>.visit-card .visit-when strong{font-size:1.15rem;line-height:1.3}#screen>.visit-card .visit-actions{display:flex;flex-wrap:wrap;gap:8px}#screen>.visit-card .visit-actions>*{flex:1 1 0;min-height:44px;min-width:0;padding-inline:8px;white-space:nowrap}'+
 /* 7: settings groups use the 8／12／16 rhythm */
 '.modal>[data-settings-group]{margin:16px 0 8px}.modal>[data-settings-group]+*{margin-top:0}.modal>.pd-anniv,.modal>[data-pd-set-notes],.modal>[data-pd-set-search]{margin-bottom:12px}'+
 /* 14, 21, 22, 23 */
 'label.reminder-toggle{display:flex;align-items:center;gap:8px;min-height:44px}label.reminder-toggle>span{flex:1}.pd-sw-state{font-weight:600;color:var(--muted,#5b665e)}label.reminder-toggle[data-pd-paused] .pd-sw-state{color:var(--warn-ink,#8a4b14)}'+
 '.pd-since{display:block;margin-top:6px;font-size:.82rem;line-height:1.4;color:var(--muted,#5b665e)}'+
 '.pd-vdiff{display:flex;align-items:center;gap:8px;min-height:44px;margin:4px 0 8px}.pd-vdiff>input{width:22px;height:22px;flex:none}'+
 '.pd-copy{min-height:44px;margin:4px 0 8px}.pd-copy-preview{display:grid;gap:2px;padding:12px 16px;margin:0 0 12px;border-radius:12px;border:1px solid color-mix(in srgb,var(--ink,#1f2a22) 18%,transparent)}.pd-copy-pets{border:0;padding:0;margin:0 0 12px;display:grid;gap:8px}.pd-copy-pet{display:flex;align-items:center;gap:8px;min-height:44px}.pd-copy-pet>input{width:22px;height:22px;flex:none}.pd-copy-pet small{display:block;color:var(--muted,#5b665e)}';
 document.head.append(s)})();

/* ===== Round 3 batch 2 (11/28)：320／深色排版、群組與觀察表單的錯誤與標籤、看診準備包公告 ===== */
let pdR3Seq=0;
/* 13: a field label that sits right above its own input/select is tied to it, so tapping the words focuses the field and screen readers read it */
function pdR3Labels(m){for(const d of m.querySelectorAll('.batch-detail-links')){const t=[...d.childNodes].find(n=>n.nodeType===3&&n.textContent.trim());if(t){const sp=pdEl('span','pd-bdl-t');sp.textContent=t.textContent.trim();t.replaceWith(sp)}}
 for(const l of m.querySelectorAll('form label.field:not([for])')){const c=l.nextElementSibling;
 if(!c||!c.matches('input:not([type=hidden]),select,textarea')||c.labels?.length)continue;if(!c.id)c.id='pd-f-'+String(c.name||'x').replace(/[^\w-]/g,'')+'-'+(++pdR3Seq);l.htmlFor=c.id}}
/* 14: switching 只列和平常不同 is announced, not only redrawn */
function pdR3VetLive(m){const l=m.querySelector('[data-pd-vdiff]');if(!l||l.dataset.pdLive)return;l.dataset.pdLive='1';
 const s=pdEl('p','cl-sr');s.setAttribute('role','status');s.setAttribute('aria-live','polite');s.dataset.pdVdiffLive='';l.after(s);
 l.querySelector('input')?.addEventListener('change',e=>{const ta=m.querySelector('#care-handoff-text'),n=(ta?.dataset.pdDiff||'').split('\n').filter(x=>x.trim()).length;
  s.textContent=e.target.checked?pdT('已改成只列和平常不同的觀察，共 '+Math.max(0,n-1)+' 行','Now showing only observations that differed'):pdT('已顯示全部觀察','Showing all observations')})}
/* 15: a group with fewer than 2 pets says why 一起記錄 is greyed out and what to do */
function pdR3Groups(m){for(const c of m.querySelectorAll('[data-pet-group]')){const b=c.querySelector('[data-action=petGroupRecord]'),meta_=c.querySelector('.pet-meta');
 const old=c.querySelector('[data-pd-group-hint]');if(!b?.disabled||!meta_){old?.remove();continue}
 const g=typeof petGroup==='function'?petGroup(c.dataset.petGroup):null,n=g?groupPets(g).length:0,need=Math.max(1,2-n);
 const t=pdT('還差 '+need+' 隻才能一起記錄，按 ✏️ 加入','Add '+need+' more pet'+(need>1?'s':'')+' with ✏️ to log together');
 if(old){if(old.textContent!==t)old.textContent=t;continue}
 const h=pdEl('small','pd-group-hint');h.dataset.pdGroupHint='';h.id='pd-gh-'+(++pdR3Seq);h.textContent=t;meta_.append(h);b.setAttribute('aria-describedby',h.id)}}
/* 11: a required choice (radio group) left empty shows the reason right under its own group, not only at the bottom of the sheet */
document.addEventListener('invalid',ev=>{const e=ev.target,f=e?.form;if(!f||e.type!=='radio'||!f.closest('.modal'))return;
 setTimeout(()=>{if(!e.isConnected||[...f.elements].some(x=>x.type==='radio'&&x.name===e.name&&x.checked))return;
  const box=e.closest('fieldset')||e.closest('.batch-chips')||e.parentElement;let p=f.querySelector('[data-pd-err-for="'+CSS.escape(e.name)+'"]');
  if(!p){p=pdEl('p','pd-ferr');p.id='pd-err-'+(++pdR3Seq);p.dataset.pdErrFor=e.name;box.after(p);box.setAttribute('aria-describedby',((box.getAttribute('aria-describedby')||'')+' '+p.id).trim())}
  p.textContent=b19Reason(e);p.hidden=false},0)},true);
/* the bottom-of-sheet message for an empty choice named the first option (「請填寫『有嘔吐』」); it now names the group */
function pdR3ChoiceName(e){const box=e.closest('fieldset')||e.closest('.batch-chips');return (box?.querySelector?.(':scope>legend')?.textContent||'').replace(/[（(][^）)]*[）)]/g,'').trim()}
{const base=b19Reason;b19Reason=function(e){if(e?.type==='radio'&&e.validity?.valueMissing){const lg=pdR3ChoiceName(e);return pdT('請先選一項'+(lg?'：'+lg:''),'Choose one'+(lg?': '+lg:''))}return base.call(this,e)}}
document.addEventListener('change',ev=>{const e=ev.target;if(e?.type!=='radio'||!e.form)return;const p=e.form.querySelector('[data-pd-err-for="'+CSS.escape(e.name)+'"]');if(p)p.hidden=true},true);
{let q=false;const run=()=>{q=false;for(const m of document.querySelectorAll('.modal')){for(const fn of [pdR3Labels,pdR3VetLive,pdR3Groups])try{fn(m)}catch(e){/* layout only */}}};
 new MutationObserver(()=>{if(!q){q=true;queueMicrotask(run)}}).observe(document.body,{childList:true,subtree:true});run()}
(()=>{const s=document.createElement('style');s.dataset.pdR3b2='';s.textContent=
 /* 2: ＋記一筆 item notes wrap instead of being cut */
 '.modal [data-pd-act] small{white-space:normal;overflow-wrap:anywhere;text-overflow:clip}'+
 /* 3: 看診準備包 text keeps a 16px size (no iOS zoom) with roomier lines */
 '#care-handoff-text{font-size:16px;line-height:1.6}'+
 /* 4, 5, 15: group rows at 320 — the name column shrinks before the buttons, greyed buttons stay readable in dark mode */
 '[data-pet-group]>.pet-meta{min-width:0;flex:1 1 auto}[data-pet-group]>.pet-meta strong{overflow-wrap:anywhere}[data-pet-group]>button{flex:none}'+
 '.pd-group-hint{display:block;margin-top:2px;font-size:.8rem;line-height:1.4;color:var(--warn-ink,#8a4b14)}'+
 '[data-theme=dark] .pd-group-hint{color:var(--warn-ink,#f0c48a)}'+
 '[data-theme=dark] [data-pet-group] .mini-button:disabled{opacity:1;color:var(--muted,#b9c4bb);border-color:color-mix(in srgb,var(--ink,#f3f6ef) 40%,transparent)}'+
 '[data-theme=dark] .pd-copy-preview{border-color:color-mix(in srgb,var(--ink,#f3f6ef) 34%,transparent)}'+
 /* 6: 紀念日與記事本 follows its group title with the same 8px as the other settings groups */
 '.modal>[data-settings-group]+.pd-anniv{margin-top:0}.modal>[data-settings-group]+.pd-anniv>.section-row:first-child{margin-top:0;min-height:0}'+
 /* 13: observation forms — the 需要「未觀察」 helper line takes the full width at 320 instead of a narrow column */
 '.batch-detail-links{grid-auto-flow:row}.batch-detail-links>.pd-bdl-t{grid-column:1/-1;width:auto;min-height:0;text-align:start;justify-content:start}'+
 '.batch-detail-links>.pd-bdl-t~button:last-child:nth-child(odd){grid-column:auto}.batch-detail-links>.pd-bdl-t~button:last-child:nth-child(even){grid-column:1/-1}';
 document.head.append(s)})();
/* ===== Round 3 batch 3 (11/28)：多隻一起建立例行照護、看診準備包食慾體重摘要、計時接續提示、清耳朵範本、順手記錄橫條 ===== */
/* keep a sheet "untouched" when we add our own controls after it opened */
function pdR3Keep(m,fn){const was=m._initial!==undefined&&m._initial===modalDraftSnapshot(m);fn();if(was)m._initial=modalDraftSnapshot(m)}
/* 18: a new care routine can also be set up for other pets — after saving, the copy sheet opens with those pets ticked (preview first) */
let PD_RMULTI=null;
function pdR3Multi(m){const f=m.querySelector('form[data-form=routine]:not([data-id])');if(!f||f.querySelector('[data-pd-rmulti]'))return;
 const others=meta.state.pets.filter(x=>x.id!==currentPet()?.id&&!isMemorialPet(x)&&!pdIsArchived(x));if(!others.length)return;
 const sub=f.querySelector('button[type=submit]');if(!sub)return;
 pdR3Keep(m,()=>{const fs=pdEl('fieldset','pd-copy-pets pd-rmulti');fs.dataset.pdRmulti='';
  fs.innerHTML='<legend>'+esc(pdT('也幫其他毛孩建立（可略過）','Also set up for (optional)'))+'</legend><p class="smallprint">'+esc(pdT('存好後會先列出預覽，確認才建立。','After saving you’ll see a preview before anything is created.'))+'</p>'+
   others.map(p=>'<label class="pd-copy-pet"><input type="checkbox" name="pd_rmulti" value="'+esc(p.id)+'"> <span>'+esc(p.name)+'</span></label>').join('');
  (sub.closest('.sheet-savebar,.sheet-actions,.two-buttons')||sub).before(fs)})}
document.addEventListener('submit',ev=>{const f=ev.target;if(!f?.matches?.('form[data-form=routine]:not([data-id])'))return;
 const ids=[...f.querySelectorAll('input[name=pd_rmulti]:checked')].map(c=>c.value);
 PD_RMULTI=ids.length?{ids,pet:currentPet()?.id,before:new Set((meta.state.care_routines||[]).map(r=>r.id)),at:Date.now()}:null},true);
function pdR3MultiNext(){const j=PD_RMULTI;if(!j)return;if(Date.now()-j.at>20000||currentPet()?.id!==j.pet){PD_RMULTI=null;return}
 if(document.querySelector('.modal form[data-form=routine]'))return;
 const r=(meta.state.care_routines||[]).find(x=>!j.before.has(x.id)&&x.pet_id===j.pet&&!x.deleted_at);if(!r)return;PD_RMULTI=null;
 pdRoutineCopy(r.id);const f=document.querySelector('.modal form[data-form=pdRoutineCopy]');if(!f)return;
 for(const c of f.querySelectorAll('input[name=pd_pet]'))if(j.ids.includes(c.value)&&!c.disabled)c.checked=true;f.dispatchEvent(new Event('change',{bubbles:true}))}
/* 20: a timer that is still going (after a reload, or while on another tab) is mentioned on Home with a way back */
function pdR3WalkNote(s){const old=s.querySelector(':scope>[data-pd-walk-pending]');
 let txt='';try{if(meta.tab==='home'&&currentPet()){const d=walkSessionOpen()?null:readWalkDraft();
  if(walkSessionOpen()&&(meta.activeWalk||meta.walkSeconds))txt=pdT((ACTIVITY[currentActivityType()]?.[1]||'活動')+'計時進行中','The '+(currentActivityType()==='play'?'play':'walk')+' timer is running');
  else if(d&&!d.invalid&&!d.runningSince)txt=pdT('上次的'+(ACTIVITY[d.type]?.[1]||'活動')+'還沒結束','Your last '+(d.type==='play'?'play':'walk')+' is not finished');
  else if(d&&!d.invalid)txt=pdT('上次的'+(ACTIVITY[d.type]?.[1]||'活動')+'計時還在進行','Your last '+(d.type==='play'?'play':'walk')+' timer is still going')}}catch(e){txt=''}
 if(!txt){old?.remove();return}if(old&&old.dataset.pdTxt===txt)return;old?.remove();
 const n=pdEl('div','pd-walk-pending');n.dataset.pdWalkPending='';n.dataset.pdTxt=txt;n.dataset.pdBlk='top';n.setAttribute('role','status');
 n.innerHTML='<span>'+pdIc('clock')+esc(txt)+'</span><button type="button" class="button outline" data-pd-act="walkGo">'+esc(pdT('回到計時','Back to timer'))+'</button>';s.prepend(n)}
/* 22: 清耳朵 joins 刷牙／剪指甲 as a common template; tapping only fills the form, the user sets the cycle and saves */
function pdR3Ears(m){const box=m.querySelector('form[data-form=routine] .routine-presets');if(!box||box.querySelector('[data-pd-act=earPreset]'))return;
 const b=pdEl('button','chip-button');b.type='button';b.dataset.pdAct='earPreset';b.textContent='👂 '+pdT('清耳朵','Ear cleaning');const c=box.querySelector('[data-id=custom]');if(c)c.before(b);else box.append(b)}
function pdR3EarFill(){const f=document.querySelector('.modal form[data-form=routine]');if(!f)return;resumeDraftEditing(f);
 f.elements.kind.value='custom';pdSet(f,'title',pdT('清耳朵','Ear cleaning'));pdSet(f,'repeat_every',1);pdSet(f,'repeat_unit','week');
 f.querySelectorAll('.routine-presets [data-action=routinePreset],.routine-presets [data-pd-act=earPreset]').forEach(b=>b.classList.toggle('on',b.dataset.pdAct==='earPreset'));
 toast(pdT('已帶入「清耳朵」，週期請依自己的安排確認','“Ear cleaning” filled in; set the cycle that suits you'))}
{const base=pdAct;pdAct=async function(a,id){
 if(a==='walkGo'){b11Write(pdSideKey(),'walk');meta.tab='walk';render();return}
 if(a==='earPreset')return pdR3EarFill();return base.call(this,a,id)}}
{const base=pdBlk;pdBlk=function(c){if(c.matches?.('[data-pd-walk-pending]')){c.dataset.pdBlk='top';return 'top'}return base(c)}}
{let q=false;const run=()=>{q=false;const s=document.getElementById('screen');if(s)try{pdR3WalkNote(s)}catch(e){/* layout only */}
 for(const m of document.querySelectorAll('.modal'))for(const fn of [pdR3Multi,pdR3Ears])try{fn(m)}catch(e){/* layout only */}
 try{pdR3MultiNext()}catch(e){/* layout only */}};
 new MutationObserver(()=>{if(!q){q=true;queueMicrotask(run)}}).observe(document.body,{childList:true,subtree:true});run()}
(()=>{const s=document.createElement('style');s.dataset.pdR3b3='';s.textContent=
 '.pd-walk-pending{display:flex;flex-wrap:wrap;align-items:center;gap:8px 12px;margin:0 0 12px;padding:12px 16px;border-radius:16px;border:1px solid color-mix(in srgb,var(--accent,#6f8f72) 35%,transparent);background:color-mix(in srgb,var(--accent,#6f8f72) 12%,var(--paper,#fff))}'+
 '.pd-walk-pending>span{flex:1 1 12em;display:flex;align-items:center;gap:8px;font-weight:600;line-height:1.4}.pd-walk-pending>.button{width:auto!important;margin:0!important;min-height:44px;flex:none}'+
 '.pd-rmulti{margin:12px 0}.pd-rmulti>.smallprint{margin:0}'+
 /* 7: 順手記錄 strip — the two choices share one row and line up with the text at 320, readable in dark mode */
 '.pd-walk-obs{display:grid!important;grid-template-columns:minmax(0,1fr) auto;align-items:center}.pd-walk-obs>span{grid-column:1/-1}'+
 '.pd-walk-obs>.button{width:100%!important;margin:0!important;justify-content:center;white-space:normal}.pd-walk-obs>.mini-link{margin:0;padding-inline:8px;display:inline-flex;align-items:center;justify-content:center}'+
 '[data-theme=dark] .pd-walk-obs,[data-theme=dark] .pd-walk-pending{background:color-mix(in srgb,var(--accent,#6f8f72) 18%,var(--paper,#1c221e));border-color:color-mix(in srgb,var(--ink,#f3f6ef) 30%,transparent);color:var(--ink,#f3f6ef)}';
 document.head.append(s)})();
/* ======================= 訂閱前端（2026-11-28，站長核准設計；收費開關關閉、無付款、無簡訊、不碰正式庫） =======================
   我的方案／邀請好友／封存毛孩只能看。權益只從 pdEntitlement() 一處讀；之後接 v45（subscriptions、effective entitlement）時只改這裡。
   本機試用與雲端在收費開關打開前一律是免費版。伺服器端的上限由 v45 擋，這裡只負責說明與隱藏新增入口。 */
const PD_BILLING_ON=false;
const PD_PLAN={free:{pets:2,photos:100,docs:30,family:1},paid:{pets:10,storage:'5 GB',family:5},price:{month:110,year:1100},familyPlan:{month:180,year:1890,seats:5,storage:'10 GB'},trialDays:14,swapDays:30};
const PD_GRACE_MS=864e5; /* 和資料庫 pawdays_grace_interval() 一樣：扣款失敗寬限 24 小時 */
/* 和資料庫 pawdays_effective_plan() 同一套規則：試用、使用中、已取消都用到本期結束；扣款失敗多 24 小時。真正的限制由資料庫擋，這裡只決定畫面。 */
function pdSubscriptionActive(sub,now=Date.now()){const end=Date.parse(sub?.current_period_end||'');if(!Number.isFinite(end))return false;
 return ['trialing','active','canceled'].includes(sub.status)?end>now:sub.status==='past_due'&&end+PD_GRACE_MS>now}
/* 讀自己的訂閱。granted＝資料庫說是訂閱版、但不是自己這筆訂閱給的。讀不到時保留同帳號上次的結果；換帳號一定清掉。 */
async function pdLoadSubscription(){
 if(!PD_BILLING_ON||meta.mode!=='cloud'||!meta.user)return;const user=meta.user.id;if(meta.subscription?.user_id!==user)meta.subscription=null;
 try{const c=await getClient(),[row,ent]=await Promise.all([c.from('subscriptions').select('user_id,status,period,current_period_end').eq('user_id',user).limit(1),c.rpc('pawdays_my_entitlements',{})]);
  if(meta.mode!=='cloud'||meta.user?.id!==user||row.error||ent.error)return;const sub=row.data?.[0]||{user_id:user,status:'none',period:null,current_period_end:null};
  meta.subscription={...sub,granted:ent.data?.plan==='subscriber'&&!pdSubscriptionActive(sub)}}catch{/* 斷線：沿用上次結果 */}}
{const base=loadCloud;loadCloud=async function(...a){const r=await base.apply(this,a);await pdLoadSubscription();return r}}
{const base=enterCloudUser;enterCloudUser=function(user){const r=base.call(this,user);if(meta.subscription&&meta.subscription.user_id!==meta.user?.id)meta.subscription=null;return r}}
{const base=returnToGuest;returnToGuest=function(...a){meta.subscription=null;return base.apply(this,a)}}
function pdEntitlement(){
 const sub=PD_BILLING_ON&&meta.mode==='cloud'&&meta.subscription?.user_id===meta.user?.id?meta.subscription||null:null;
 const paid=pdSubscriptionActive(sub)||!!sub?.granted;
 const end=sub?.current_period_end?new Date(sub.current_period_end):null;
 const trialLeft=sub?.status==='trialing'&&end?Math.max(0,Math.ceil((end-Date.now())/864e5)):null;
 const endsAt=end?new Date(end.getTime()+(sub.status==='past_due'?PD_GRACE_MS:0)):null;
 return {plan:paid?'paid':'free',status:sub?.status||'free',endsAt,period:sub?.period||null,trialLeft,
  petLimit:paid?PD_PLAN.paid.pets:PD_PLAN.free.pets,photoLimit:paid?null:PD_PLAN.free.photos,
  familyLimit:paid?PD_PLAN.paid.family:PD_PLAN.free.family,billingOn:PD_BILLING_ON,source:meta.mode==='cloud'?'cloud':'local',invites:Number(sub?.referral_count||0)}}
function pdPlanWhen(d){return d.toLocaleString(currentLocale()==='en'?'en-GB':'zh-TW',{month:'numeric',day:'numeric',hour:'2-digit',minute:'2-digit',hour12:false})}
function pdIsArchived(p){return !!p?.archived_at}
function pdArchivedPets(){return (meta.state.pets||[]).filter(pdIsArchived)}
function pdPlanSheet(){const e=pdEntitlement(),paid=e.plan==='paid',arch=pdArchivedPets();
 const row=(k,f,s)=>'<tr><th scope="row">'+esc(k)+'</th><td>'+esc(f)+'</td><td>'+esc(s)+'</td></tr>';
 const now='<div class="pd-plan-now" data-pd-plan-now><small>'+esc(pdT('目前方案','Current plan'))+'</small><strong>'+esc(paid?pdT('訂閱版','Subscription'):pdT('免費版','Free'))+'</strong>'+
  (e.trialLeft!=null?'<span class="pd-plan-pill">'+esc(pdT('試用剩 '+e.trialLeft+' 天・到期不自動續訂','Trial: '+e.trialLeft+' days left, no auto-renew'))+'</span>':'')+
  (paid&&e.endsAt&&(e.status==='canceled'||e.status==='past_due')?'<span class="pd-plan-pill" data-pd-plan-ends>'+esc(e.status==='canceled'?pdT('已取消・可用到 '+pdPlanWhen(e.endsAt),'Cancelled, works until '+pdPlanWhen(e.endsAt)):pdT('扣款失敗・可用到 '+pdPlanWhen(e.endsAt),'Payment failed, works until '+pdPlanWhen(e.endsAt)))+'</span>':'')+
  '<span class="pd-plan-src">'+esc(e.source==='cloud'?pdT('雲端帳號','Cloud account'):pdT('本機試用','Local trial'))+'</span></div>';
 const table='<table class="pd-plan-table" data-pd-plan-table><thead><tr><th scope="col"><span class="pd-sr">'+esc(pdT('項目','Feature'))+'</span></th><th scope="col">'+esc(pdT('免費版','Free'))+'<br><small>NT$0</small></th><th scope="col">'+esc(pdT('訂閱版（月費／年費）','Subscription (monthly / yearly)'))+'<br><small>'+esc(pdT('NT$'+PD_PLAN.price.month+'／月・NT$'+PD_PLAN.price.year.toLocaleString('en-US')+'／年','NT$'+PD_PLAN.price.month+'/mo · NT$'+PD_PLAN.price.year.toLocaleString('en-US')+'/yr'))+'</small></th></tr></thead><tbody>'+
  row(pdT('毛孩','Pets'),pdT(PD_PLAN.free.pets+' 隻',PD_PLAN.free.pets+' pets'),pdT(PD_PLAN.paid.pets+' 隻',PD_PLAN.paid.pets+' pets'))+
  row(pdT('雲端照片','Cloud photos'),pdT(PD_PLAN.free.photos+' 張',PD_PLAN.free.photos+' photos'),pdT('共 '+PD_PLAN.paid.storage,PD_PLAN.paid.storage+' total'))+
  row(pdT('雲端文件','Cloud documents'),pdT(PD_PLAN.free.docs+' 份（和照片分開算）',PD_PLAN.free.docs+' (counted apart from photos)'),pdT('含在 '+PD_PLAN.paid.storage,'Within '+PD_PLAN.paid.storage))+
  row(pdT('家人共享','Family sharing'),pdT('1 位・試用 14 天','1 person, 14-day trial'),pdT('每隻最多 '+PD_PLAN.paid.family+' 位','Up to '+PD_PLAN.paid.family+' per pet'))+
  row(pdT('推播提醒','Push reminders'),'—','✓')+
  row(pdT('每日紀錄・走失卡・匯出','Daily records, lost-pet card, export'),'✓','✓')+'</tbody></table>';
 const soon='<p class="pd-plan-soon" data-pd-plan-soon>'+esc(pdT('訂閱版規劃中，目前未開放付費。','Subscription plans are in development. Payments are currently unavailable.'))+'</p>'+
  '<p class="pd-plan-price" data-pd-plan-price><strong>'+esc(pdT('月費 NT$'+PD_PLAN.price.month+'／年費 NT$'+PD_PLAN.price.year.toLocaleString('en-US')+'（年繳省 NT$'+(PD_PLAN.price.month*12-PD_PLAN.price.year)+'）','Monthly NT$'+PD_PLAN.price.month+' / Yearly NT$'+PD_PLAN.price.year.toLocaleString('en-US')+' (yearly saves NT$'+(PD_PLAN.price.month*12-PD_PLAN.price.year)+')'))+'</strong><span>'+esc(pdT('第一次訂閱多送 1 個月','First subscription: 1 extra month free'))+'</span></p>';
 const trial='<p class="smallprint">'+esc(pdT('免費試用 '+PD_PLAN.trialDays+' 天：一般試用或好友邀請二選一，每個 Email 一次，到期不自動續訂。','Free '+PD_PLAN.trialDays+'-day trial: regular or friend invite, one or the other, once per email; no auto-renew.'))+'</p>';
 const archived=arch.length?'<h4 class="pd-plan-h" data-pd-plan-archived>'+esc(pdT('已封存的毛孩','Archived pets'))+'</h4>'+arch.map(p=>'<div class="pd-plan-pet"><span>'+esc(p.name||'')+'</span><span class="pd-badge">'+esc(pdT('只能看','View only'))+'</span></div>').join('')+
  '<button type="button" class="button outline wide" disabled data-pd-plan-repick>'+esc(pdT('重選繼續使用的 '+PD_PLAN.free.pets+' 隻（上線後開放）','Re-pick your '+PD_PLAN.free.pets+' active pets (after launch)'))+'</button><p class="smallprint">'+esc(pdT('每 '+PD_PLAN.swapDays+' 天可以換一次。','You can switch once every '+PD_PLAN.swapDays+' days.'))+'</p>':'';
 const rules='<details class="pd-plan-rules" data-pd-plan-rules><summary>'+esc(pdT('到期或降回免費版會怎樣？','What happens when it ends or you go back to Free?'))+'</summary><ul>'+
  [pdT('紀錄都留著，隨時能看、能匯出。','Every record stays; you can always view and export it.'),
   pdT('預設保留最早加入的 '+PD_PLAN.free.pets+' 隻繼續記錄，其他毛孩封存成「只能看」。','The '+PD_PLAN.free.pets+' earliest pets stay active; the rest become view only.'),
   pdT('超過 '+PD_PLAN.free.photos+' 張的照片不刪，只是不能再上傳新的。','Photos over '+PD_PLAN.free.photos+' aren’t deleted; you just can’t add new ones.'),
   pdT('共享給家人的毛孩停在降級當天：家人只能看，不能新增。重新訂閱就恢復。','Shared pets freeze on the day you go back: family can view but not add. Subscribe again to restore.'),
   pdT('推播提醒停止，App 裡的待辦照常顯示。','Push reminders stop; in-app to-dos still show.'),
   pdT('扣款失敗有 24 小時寬限，期間功能照常。','A failed payment has a 24-hour grace period with everything working.'),
   pdT('取消後可以用到這期結束。','After canceling, you keep it until the end of the current period.'),
   pdT('折價券一次只能用一張。','Only one coupon can be used at a time.')].map(t=>'<li>'+esc(t)+'</li>').join('')+'</ul></details>';
 /* 家庭方案（站長 11/28 核准的規則）：只說明、規劃中，沒有購買按鈕；v46 未套用 */
 const fam='<details class="pd-plan-rules" data-pd-plan-family><summary>'+esc(pdT('家庭方案（規劃中）','Family plan (coming later)'))+'</summary>'+
  '<p class="pd-plan-price" data-pd-plan-family-price><strong>'+esc(pdT('月費 NT$'+PD_PLAN.familyPlan.month+'／年費 NT$'+PD_PLAN.familyPlan.year.toLocaleString('en-US'),'Monthly NT$'+PD_PLAN.familyPlan.month+' / Yearly NT$'+PD_PLAN.familyPlan.year.toLocaleString('en-US')))+'</strong><span>'+esc(pdT('一人付費，全家一起用','One person pays, the whole family uses it'))+'</span></p><ul>'+
  [pdT('最多 '+PD_PLAN.familyPlan.seats+' 個帳號，含付費的管理者。','Up to '+PD_PLAN.familyPlan.seats+' accounts, including the paying manager.'),
   pdT('全家共用 '+PD_PLAN.familyPlan.storage+'。','The family shares '+PD_PLAN.familyPlan.storage+'.'),
   pdT('家庭裡共享的毛孩，不佔成員自己的毛孩名額。','Pets shared inside the family don’t count toward a member’s own pet limit.'),
   pdT('管理者自動有訂閱版的權益，不用另外買。','The manager gets Subscription features without buying it separately.'),
   pdT('成員自己的毛孩照自己的方案（免費版 '+PD_PLAN.free.pets+' 隻）。','A member’s own pets follow their own plan ('+PD_PLAN.free.pets+' on Free).'),
   pdT('邀請 7 天內有效；一個人同時只能在一個家庭。','Invites last 7 days; each person can be in one family at a time.'),
   pdT('退出或被移除，家庭給的權限立刻收回。','Leaving or being removed ends family access right away.'),
   pdT('到期有 24 小時寬限，之後只能看、能匯出。','After it ends there’s a 24-hour grace period, then view and export only.'),
   pdT('管理者看得到成員名單，看不到成員自己的毛孩。','The manager sees the member list, not members’ own pets.')].map(t=>'<li>'+esc(t)+'</li>').join('')+'</ul>'+
  '<p class="smallprint">'+esc(pdT('家庭方案規劃中，目前不能購買。','The family plan is still being planned and can’t be bought yet.'))+'</p></details>';
 modal(pdT('我的方案','My plan'),now+table+soon+trial+archived+rules+fam+
  '<button type="button" class="button secondary wide" data-pd-act="invite">'+pdIc('gift')+esc(pdT('邀請好友・各得 14 天試用','Invite a friend: 14-day trial each'))+'</button>'+
  '<p class="smallprint">'+esc(pdT('已記下的紀錄不會因為方案改變被鎖住，免費版也能隨時匯出。','Records you’ve saved are never locked by a plan change, and Free can always export.'))+'</p>')}
function pdInviteSheet(){const e=pdEntitlement();
 const tiers=[[1,pdT('雙方各得 14 天訂閱版試用（和一般試用二選一）','14-day Subscription trial for both of you (instead of the regular trial)')],
  [2,pdT('免費版永久多 20 張照片','+20 photos on Free, for good')],[3,pdT('第一次付訂閱費打 8 折','20% off your first Subscription payment')],
  [5,pdT('開始付費時加送 1 個月（和「第一次訂閱多送 1 個月」不能一起用，兩個都有時只送 1 個月）','1 extra month when you start paying (not combinable with the first-subscription bonus month; you get one month)')],[10,pdT('「推廣大使」徽章＋年費第一年 7 折','“Ambassador” badge + 30% off the first year')]];
 modal(pdT('邀請好友','Invite friends'),
  '<div class="pd-invite-code" data-pd-invite-code><small>'+esc(pdT('你的邀請碼','Your invite code'))+'</small><strong>'+esc(e.billingOn?'—':pdT('上線後才能產生邀請碼','Invite codes open after launch'))+'</strong>'+
  '<button type="button" class="button outline" disabled>'+esc(pdT('複製連結','Copy link'))+'</button></div>'+
  '<p class="pd-invite-count" data-pd-invite-count>'+esc(pdT('已成功邀請 '+e.invites+' 位','Friends joined: '+e.invites))+'</p>'+
  '<table class="pd-plan-table pd-invite-table" data-pd-invite-tiers><thead><tr><th scope="col">'+esc(pdT('邀請成功','Friends'))+'</th><th scope="col">'+esc(pdT('你得到','You get'))+'</th></tr></thead><tbody>'+
  tiers.map(([n,t])=>'<tr'+(e.invites>=n?' class="on"':'')+'><th scope="row">'+esc(pdT('第 '+n+' 位','#'+n))+'</th><td>'+esc(t)+'</td></tr>').join('')+'</tbody></table>'+
  '<p class="smallprint">'+esc(pdT('需要驗證 Email，每個 Email 只能領一次試用；好友要開始使用（新增毛孩並記錄 3 天）邀請才算成功。邀請碼只能用一次，30 天內有效；折扣券 90 天內有效、只能用一次。所有優惠都不能換成免費訂閱。','Email verification is required, and each email gets the trial once. An invite counts once your friend starts using PawDays (adds a pet and records on 3 days). Each code works once within 30 days; coupons last 90 days and work once. No reward turns into a free subscription.'))+'</p>')}
/* 封存毛孩：畫面標示「已封存・只能看與匯出」，新增與編輯入口收起；匯出、看診摘要、搜尋照常 */
const PD_ARCH_BLOCK=/^(add|edit|quick|log|walkToggle|walkSave|observationGroup|routine|med|weight|grooming|careAdd|petGroupRecord|fundExpense|fundDeposit|todayTasks|completeTask|toggleTask|doseTake)/;
const PD_GROUP_WRITE=/^(petGroup(Record|Walk|Obs|Diary|Fund)|groupWalkStart)$/;
function pdArchGuard(){const p=currentPet(),on=pdIsArchived(p),de=document.documentElement;if(on!==de.hasAttribute('data-pd-archived')){if(on)de.setAttribute('data-pd-archived','');else de.removeAttribute('data-pd-archived')}
 const s=document.getElementById('screen');if(!s)return;const old=s.querySelector(':scope>[data-pd-archived-note]');if(!on){old?.remove();return}if(old)return;
 const n=pdEl('div','pd-archived-note');n.dataset.pdArchivedNote='';n.dataset.pdBlk='top';n.setAttribute('role','status');
 n.innerHTML='<span>'+esc(pdT('已封存・只能看與匯出','Archived: view and export only'))+'</span><button type="button" class="mini-link" data-pd-act="planSheet">'+esc(pdT('我的方案','My plan'))+'</button>';s.prepend(n)}
{const base=handleAction;handleAction=async function(action,...a){
 if(action==='premium')return pdPlanSheet();
 if(PD_GROUP_WRITE.test(String(action))){const g=petGroup(a[0]);if(g&&groupPets(g).some(pdIsArchived)){toast(pdT('這個群組有已封存的毛孩，不能一起新增紀錄。請先把它移出群組。','This group has an archived pet, so group entries are off. Remove it from the group first.'),'warning');return}}
 if(typeof action==='string'&&PD_ARCH_BLOCK.test(action)&&pdIsArchived(currentPet())){toast(pdT('這隻毛孩已封存，只能看與匯出','This pet is archived: view and export only'));return}
 return base.call(this,action,...a)}}
{const base=pdAct;pdAct=async function(a,id){
 if(a==='planSheet')return pdPlanSheet();if(a==='invite')return pdInviteSheet();
 if(pdIsArchived(currentPet())&&['fab','careAdd','quickWeight','addDiary','fundExpense','groomingMenu','todayTasks','play','obsGroup','abnormal','groupLog'].includes(a)){toast(pdT('這隻毛孩已封存，只能看與匯出','This pet is archived: view and export only'));return}
 return base.call(this,a,id)}}
{const base=pdBlk;pdBlk=function(c){if(c.matches?.('[data-pd-archived-note]')){c.dataset.pdBlk='top';return 'top'}return base(c)}}
/* 設定：「方案說明」改叫「我的方案」，旁邊加「邀請好友」 */
function pdPlanSettings(m){const b=m.querySelector(':scope>[data-action=premium]');if(!b||b.dataset.pdPlan)return;b.dataset.pdPlan='1';
 const h=b.previousElementSibling;if(h?.matches('[data-settings-group]'))h.textContent=pdT('我的方案','My plan');
 b.textContent=pdT('我的方案・','My plan: ')+(pdEntitlement().plan==='paid'?pdT('訂閱版','Subscription'):pdT('免費版','Free'));
 const i=pdEl('button','button outline wide');i.type='button';i.dataset.pdAct='invite';i.innerHTML=pdIc('gift')+esc(pdT('邀請好友','Invite friends'));b.after(i)}
{let q=false;const run=()=>{q=false;try{pdArchGuard()}catch(e){/* layout only */}for(const m of document.querySelectorAll('.modal'))try{pdPlanSettings(m)}catch(e){/* layout only */}};
 new MutationObserver(()=>{if(!q){q=true;queueMicrotask(run)}}).observe(document.body,{childList:true,subtree:true});run()}
(()=>{const s=document.createElement('style');s.dataset.pdPlans='';s.textContent=
 '.pd-plan-now,.pd-invite-code{display:flex;flex-wrap:wrap;align-items:baseline;gap:4px 10px;padding:12px 16px;border-radius:16px;background:var(--green2);margin:0 0 12px}'+
 '.pd-plan-now>small,.pd-invite-code>small{flex-basis:100%;font-size:11px;color:var(--muted)}.pd-plan-now>strong{font-size:22px}.pd-invite-code>strong{flex:1 1 10em;font-size:15px}'+
 '.pd-invite-code>.button{margin:0!important;width:auto;min-height:44px}.pd-plan-pill{font-size:12px;font-weight:700;color:var(--green)}.pd-plan-src{margin-left:auto;font-size:11px;color:var(--muted)}'+
 '.pd-plan-table{width:100%;border-collapse:collapse;font-size:12px;margin:0 0 8px;table-layout:fixed}.pd-plan-table th,.pd-plan-table td{padding:8px 6px;border-bottom:1px solid var(--line);text-align:center;vertical-align:middle;overflow-wrap:anywhere}'+
 '.pd-plan-table th[scope=row]{text-align:left;font-weight:600}.pd-plan-table thead th{font-size:12px}.pd-plan-table thead small{font-weight:400;color:var(--muted)}.pd-invite-table td{text-align:left}.pd-invite-table thead th:first-child{width:5.5em}.pd-invite-table tr.on{background:var(--green2)}'+
 '.pd-plan-soon{font-size:13px;font-weight:700;color:var(--green);margin:8px 0 0}.pd-plan-price{display:flex;flex-wrap:wrap;align-items:baseline;gap:4px 8px;margin:4px 0 0;font-size:14px}.pd-plan-price span{font-size:13px;color:var(--muted)}.pd-plan-h{font-size:14px;margin:16px 0 8px}.pd-plan-pet{display:flex;align-items:center;justify-content:space-between;gap:8px;padding:8px 0;border-bottom:1px solid var(--line)}'+
 '.pd-badge{font-size:11px;font-weight:700;padding:4px 10px;border-radius:999px;background:var(--peach);color:#79644f;white-space:nowrap}'+
 '.pd-sr{position:absolute;width:1px;height:1px;margin:-1px;padding:0;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap;border:0}'+'.pd-plan-rules{margin:12px 0 0}.pd-plan-rules>summary{min-height:44px;display:flex;align-items:center;font-weight:700;font-size:13px;cursor:pointer}.pd-plan-rules ul{margin:0;padding-left:20px;font-size:12px;line-height:1.7}'+
 '.pd-invite-count{font-size:13px;font-weight:700;margin:0 0 8px}'+
 '.pd-archived-note{display:flex;align-items:center;justify-content:space-between;gap:8px;margin:0 0 12px;padding:12px 16px;border-radius:16px;background:var(--peach);color:#79644f;font-weight:700;font-size:13px}.pd-archived-note .mini-link{min-height:44px}'+
 '[data-pd-archived] #pd-fab,[data-pd-archived] #screen [data-action^=add],[data-pd-archived] #screen [data-action^=edit],[data-pd-archived] #screen [data-action^=quick],[data-pd-archived] #screen [data-pd-act=careAdd],[data-pd-archived] #screen [data-action=walkToggle]{display:none!important}'+
 '[data-theme=dark] .pd-plan-now,[data-theme=dark] .pd-invite-code{background:color-mix(in srgb,var(--accent,#6f8f72) 18%,var(--paper,#1c221e));color:var(--ink,#f3f6ef)}'+
 '[data-theme=dark] .pd-badge,[data-theme=dark] .pd-archived-note{background:color-mix(in srgb,#c9a27f 25%,var(--paper,#1c221e));color:var(--ink,#f3f6ef)}';
 document.head.append(s)})();
/* ======================= 第 4 輪第 1 批：排版（2026-11-28） =======================
   A1 鍵盤開著時儲存鍵還看得到；A2 體重圖 320 寬字級與點資料點看數值；A5／A6 以測試鎖住；A7 照片空狀態縮成一行；A8 深色圖表對比。 */
/* A1: when the keyboard shrinks the visible area, the form's own save button sticks to the bottom of the sheet */
function pdKb(){const vv=window.visualViewport,h=vv?.height||innerHeight,a=document.activeElement,de=document.documentElement;
 const on=!!(a?.matches?.('input:not([type=checkbox]):not([type=radio]):not([type=file]),textarea,select')&&a.closest('.modal form'))&&(h<innerHeight*.8||h<560);
 if(on!==de.hasAttribute('data-pd-kb')){if(on)de.setAttribute('data-pd-kb','');else de.removeAttribute('data-pd-kb')}
 if(on){const f=a.closest('form'),s=[...f.querySelectorAll('button[type=submit],button:not([type])')].filter(b=>b.offsetParent&&!b.closest('.sheet-savebar,.med-save-actions,.share-savebar,.sticky-save')).at(-1);
  document.querySelectorAll('[data-pd-kb-save]').forEach(b=>{if(b!==s)delete b.dataset.pdKbSave});if(s)s.dataset.pdKbSave=''}
 else document.querySelectorAll('[data-pd-kb-save]').forEach(b=>delete b.dataset.pdKbSave)}
window.visualViewport?.addEventListener('resize',()=>{try{pdKb()}catch(e){/* layout only */}});
document.addEventListener('focusin',()=>{try{pdKb()}catch(e){/* layout only */}});document.addEventListener('focusout',()=>setTimeout(()=>{try{pdKb()}catch(e){/* layout only */}},50));
/* A2: tapping the weight chart shows the nearest point's date and value under it */
function pdWeightPick(svg,ev){const dots=[...svg.querySelectorAll('circle.weight-dot')];if(!dots.length)return;
 const r=svg.getBoundingClientRect(),vx=(ev.clientX-r.left)/r.width*330;let best=dots[0],bd=1e9;for(const d of dots){const dd=Math.abs(Number(d.getAttribute('cx'))-vx);if(dd<bd){bd=dd;best=d}}
 dots.forEach(d=>d.classList.toggle('pd-on',d===best));const t=best.querySelector('title')?.textContent||'';
 let c=svg.nextElementSibling;if(!c?.matches?.('[data-pd-wpick]')){c=pdEl('p','pd-wpick');c.dataset.pdWpick='';c.setAttribute('role','status');c.setAttribute('aria-live','polite');svg.after(c)}c.textContent=t}
document.addEventListener('click',e=>{const s=e.target.closest?.('svg.weight-svg');if(s)try{pdWeightPick(s,e)}catch(err){/* display only */}});
(()=>{const s=document.createElement('style');s.dataset.pdR4b1='';s.textContent=
 /* A1 */
 'html[data-pd-kb] .modal form [data-pd-kb-save]{position:sticky;bottom:0;z-index:3;box-shadow:0 -8px 16px var(--paper)}'+
 /* A2: readable labels at 320 (the chart scales down with the screen) and a bigger, visible picked point */
 '.weight-svg{cursor:pointer}.weight-svg text{font-size:12px}@media(max-width:359px){.weight-svg text{font-size:13px}}.weight-dot.pd-on{r:6;stroke-width:2.5}'+
 '.pd-wpick{margin:0 0 8px;font-size:13px;font-weight:700;text-align:center;color:var(--ink)}.pd-wpick:empty{display:none}'+
 /* A7: an empty photo wall is one short line with its button beside it */
 '#screen[data-focus-tab=gallery] .empty{display:flex;flex-wrap:wrap;align-items:center;justify-content:center;gap:8px 12px;padding:16px;line-height:1.5}#screen[data-focus-tab=gallery] .empty br{display:none}#screen[data-focus-tab=gallery] .empty .button{margin:0}'+
 /* A8: chart text and lines keep at least 4.5:1 on the dark surface */
 '[data-theme=dark] .weight-svg text{fill:var(--ink,#f3f6ef);opacity:.86}[data-theme=dark] .weight-axis{stroke:color-mix(in srgb,var(--ink,#f3f6ef) 45%,transparent)}[data-theme=dark] .weight-dot{stroke:var(--paper,#1c221e)}';
 document.head.append(s)})();
/* ======================= 綁定登入方式（2026-11-28，站長核准） =======================
   設定 → 帳號：列出已綁定的 Email／Google／Apple，可再綁定；至少有 2 種時才能解除一種（先確認）。
   Google 已在正式庫啟用；Apple 尚未設定，只有 window.PAWDAYS_AUTH_APPLE===true 時才出現（綁定與「用 Apple 登入」都一樣）。
   本機試用只說明「登入雲端帳號後才能綁定」。不會搬動本機資料，也不在這裡改登入提供者設定。 */
function pdAppleOn(){return window.PAWDAYS_AUTH_APPLE===true}
const PD_AUTH_NAME={email:'Email',google:'Google',apple:'Apple'};
async function pdIdentities(){try{const c=await getClient(),{data,error}=await c.auth.getUserIdentities();if(error)return null;return data?.identities||[]}catch{return null}}
function pdLinkRow(p,linked,canUnlink){const n=PD_AUTH_NAME[p]||p;
 return '<div class="pd-link-row" data-pd-link-row="'+esc(p)+'"><span class="pd-link-name">'+esc(n)+'</span>'+(linked?'<span class="pd-badge pd-ok">'+esc(pdT('已綁定','Linked'))+'</span>'+(canUnlink?'<button type="button" class="mini-link" data-pd-act="unlinkAuth" data-pd-id="'+esc(p)+'">'+esc(pdT('解除','Unlink'))+'</button>':''):
  (p==='google'?'<button type="button" class="button outline" data-action="mcLinkGoogle">':'<button type="button" class="button outline" data-pd-act="linkAuth" data-pd-id="'+esc(p)+'">')+esc(pdT('綁定 '+n,'Link '+n))+'</button>')+'</div>'}
mcAccountSection=async function(sheet){
 if(!sheet||sheet.querySelector('[data-pd-link]'))return;
 const box=pdEl('div','panel pd-link');box.dataset.pdLink='';box.dataset.mcLink='';const head='<h3 class="settings-group">'+esc(pdT('綁定登入方式','Linked sign-in methods'))+'</h3>';
 const place=()=>{const after=sheet.querySelector('[data-action=syncNow]');if(after)after.after(box);else (sheet.querySelector('.modal-body,.sheet-body')||sheet).append(box)};
 if(meta.mode!=='cloud'){box.innerHTML=head+'<p class="caption" data-pd-link-guest>'+esc(pdT('登入雲端帳號後才能綁定','Sign in to a cloud account to link'))+'</p>';place();return}
 const origin=mcOrigin(),ids=await pdIdentities();if(!mcSameView(origin)||!sheet.isConnected||document.querySelector('.modal')!==sheet)return;
 if(!ids){box.innerHTML=head+'<p class="caption">'+esc(pdT('暫時讀不到登入方式，請稍後再試','Sign-in methods are unavailable right now'))+'</p>';place();return}
 const have=new Set(ids.map(i=>i.provider)),list=['email','google'].concat(pdAppleOn()||have.has('apple')?['apple']:[]);
 box._pdIds=ids;box.innerHTML=head+list.filter(p=>p!=='email'||have.has('email')).map(p=>pdLinkRow(p,have.has(p),have.has(p)&&ids.length>=2)).join('')+
  '<p class="smallprint">'+esc(pdT('綁定後用哪一種登入都是同一個帳號，資料不會分成兩份；至少要留一種登入方式。','Linked methods all sign in to the same account; your records stay in one place. At least one method always stays.'))+'</p>';place()};
async function pdLinkAuth(provider){if(provider==='apple'&&!pdAppleOn())return;if(meta.mode!=='cloud')throw Error(pdT('登入雲端帳號後才能綁定','Sign in to a cloud account to link'));
 const origin=mcOrigin();const c=await getClient();const {data,error}=await c.auth.linkIdentity({provider,options:{redirectTo:location.href.split('#')[0],skipBrowserRedirect:true}});if(!mcSameIdentity(origin))return;
 if(error)throw Error(/manual linking/i.test(error.message||'')?pdT('伺服器尚未開放帳號綁定，請稍後再試','Account linking is not enabled on the server yet'):/already/i.test(error.message||'')?pdT('這個帳號已經連到另一個 PawDays 帳號','This account is already linked to another PawDays account'):pdT('綁定失敗，請稍後再試','Linking failed; please try again'));
 let target;try{target=new URL(data?.url);if(target.protocol!=='https:'||target.username||target.password)throw Error('bad')}catch{throw Error(pdT('綁定連結無法使用，請稍後再試','The linking URL is unavailable; please try again'))}
 mcNavigateGoogle(target.href)}
async function pdUnlinkAuth(provider){if(meta.mode!=='cloud')return;const box=document.querySelector('.modal [data-pd-link]'),ids=box?._pdIds||await pdIdentities()||[];
 if(ids.length<2)throw Error(pdT('至少要留一種登入方式','At least one sign-in method must stay'));const id=ids.find(i=>i.provider===provider);if(!id)return;
 if(!confirm(pdT('解除「'+(PD_AUTH_NAME[provider]||provider)+'」後，就不能再用它登入這個帳號。確定嗎？','After unlinking '+(PD_AUTH_NAME[provider]||provider)+', you can’t use it to sign in to this account. Continue?')))return;
 const origin=mcOrigin(),c=await getClient(),{error}=await c.auth.unlinkIdentity(id);if(!mcSameIdentity(origin))return;if(error)throw Error(pdT('解除失敗，請稍後再試','Unlinking failed; please try again'));
 toast(pdT('已解除 '+(PD_AUTH_NAME[provider]||provider)+'，資料不變','Unlinked '+(PD_AUTH_NAME[provider]||provider)+'; your records are unchanged'));
 const sh=document.querySelector('.modal');sh?.querySelector('[data-pd-link]')?.remove();if(sh)await mcAccountSection(sh)}
async function pdAppleSignin(){if(!pdAppleOn()||meta.mode==='cloud')return;const c=await getClient();
 const {data,error}=await c.auth.signInWithOAuth({provider:'apple',options:{redirectTo:location.href.split('#')[0],skipBrowserRedirect:true}});if(error)throw Error(pdT('Apple 登入暫時無法使用，可以先用本機試用','Sign in with Apple is unavailable; you can keep using the local trial'));
 let target;try{target=new URL(data?.url);if(target.protocol!=='https:'||target.username||target.password)throw Error('bad')}catch{throw Error(pdT('Apple 登入連結無法使用，請稍後再試','The Apple sign-in link is unavailable; please try again'))}mcNavigateGoogle(target.href)}
/* 登入畫面：「用 Apple 登入」只在旗標打開時出現，放在 Google 登入旁邊 */
function pdAppleLoginButton(m){if(!pdAppleOn()||meta.mode==='cloud'||m.querySelector('[data-pd-act=appleSignin]'))return;const anchor=m.querySelector('[data-action=googleSignin]')||m.querySelector('form[data-form=login]')||[...m.querySelectorAll(':scope>[data-settings-group]')].find(h=>h.textContent.trim()==='登入與帳號')?.nextElementSibling;if(!anchor)return;
 const b=pdEl('button','button outline wide pd-apple');b.type='button';b.dataset.pdAct='appleSignin';b.textContent=pdT('用 Apple 登入','Sign in with Apple');anchor.after(b)}
{const base=pdAct;pdAct=async function(a,id){if(a==='linkAuth')return pdLinkAuth(id);if(a==='unlinkAuth')return pdUnlinkAuth(id);if(a==='appleSignin')return pdAppleSignin();return base.call(this,a,id)}}
{let q=false;const run=()=>{q=false;for(const m of document.querySelectorAll('.modal'))try{pdAppleLoginButton(m)}catch(e){/* layout only */}};
 new MutationObserver(()=>{if(!q){q=true;queueMicrotask(run)}}).observe(document.body,{childList:true,subtree:true});run()}
(()=>{const s=document.createElement('style');s.dataset.pdLink='';s.textContent=
 '.pd-link{margin:12px 0}.pd-link>.settings-group{margin-top:0}.pd-link-row{display:flex;align-items:center;justify-content:space-between;gap:8px;min-height:48px;border-bottom:1px solid var(--line)}'+
 '.pd-link-name{flex:1;font-weight:700;font-size:14px}.pd-link-row>.button{margin:0!important;width:auto;min-height:44px;display:inline-flex;align-items:center;justify-content:center}.pd-link-row>.mini-link{min-height:44px;padding:0 8px}'+
 '.pd-badge.pd-ok{background:var(--green2);color:var(--green)}.pd-apple{display:flex;align-items:center;justify-content:center}';
 document.head.append(s)})();
/* 無障礙（11/28 axe 基準）：每個分頁都有一個 h1（只給螢幕閱讀器，畫面不變）；打卡鈕的朗讀名稱一定包含畫面上的字 */
function pdA11yHeading(){const scr=document.getElementById('screen');if(!scr)return;const bar=document.querySelector('.tabbar');
 const sel=bar?.querySelector('[aria-current=page]')||bar?.querySelector('.selected');const label=(sel?.querySelector('small')?.textContent||sel?.textContent||'').trim()||'PawDays';
 let h=document.getElementById('pd-page-h1');if(!h){h=document.createElement('h1');h.id='pd-page-h1';h.className='pd-sr-only';scr.before(h)}
 const text='PawDays · '+label;if(h.textContent!==text)h.textContent=text}
function pdA11yDose(){for(const b of document.querySelectorAll('.dose-check[aria-label]')){const vis=(b.textContent||'').replace(/\s+/g,' ').trim(),lab=b.getAttribute('aria-label')||'';
 if(!vis||lab.includes(vis))continue;const base=b.dataset.pdAriaBase&&lab===b.dataset.pdAriaFull?b.dataset.pdAriaBase:lab;const full=vis+'：'+base;b.dataset.pdAriaBase=base;b.dataset.pdAriaFull=full;b.setAttribute('aria-label',full)}}
{let q=false;const run=()=>{q=false;try{pdA11yHeading()}catch(e){/* a11y only */}try{pdA11yDose()}catch(e){/* a11y only */}};
 new MutationObserver(()=>{if(!q){q=true;queueMicrotask(run)}}).observe(document.body,{childList:true,subtree:true,attributes:true,attributeFilter:['class','aria-current']});run()}
(()=>{const s=document.createElement('style');s.dataset.pdA11y='';s.textContent='.pd-sr-only{position:absolute!important;width:1px;height:1px;padding:0;margin:-1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap;border:0}';document.head.append(s)})();
/* ======================= 第 4 輪第 3 批（2026-11-28）=======================
   A3＋#18 醫療時間軸依類型篩選（單列橫滑、不換行；切換毛孩自動回到「全部」= #27）；
   A4 設定頁：沒有圖示的列補上同一格線圖示，標題、說明、箭頭三欄對齊；「隱藏倒數」併到「紀念日與記事本」標題那一行；
   A5 首頁沒有釘選備忘或回診時，「記事本與備忘」縮成標題列上的一個圓形圖示鈕，不再自己佔一行；
   #12 雲端模式在「重新讀取」旁顯示最後同步時間，讀取失敗會說明並可再試；#13 登入區一句話說清楚本機試用和登入的差別。
   只改畫面，不改資料、不碰方案規則。 */
/* A3＋#18＋#27 */
let PD_HK={pet:'',kind:'all'};
function pdHkKind(r){return Object.prototype.hasOwnProperty.call(labelKind,r?.kind)?r.kind:'other'}
function pdHk(){const id=currentPet()?.id||'';if(PD_HK.pet!==id)PD_HK={pet:id,kind:'all'};return PD_HK.kind}
{const base=pagedList;pagedList=function(key,items,fn){if(key==='health'&&meta.tab==='health'&&Array.isArray(items)){const k=pdHk();if(k!=='all'){const f=items.filter(r=>pdHkKind(r)===k);if(f.length)items=f;else PD_HK.kind='all'}}return base.call(this,key,items,fn)}}
function pdHealthFilter(s){if(meta.tab!=='health'||!currentPet())return;
 const head=[...s.querySelectorAll('.section-row')].find(r=>/^(醫療時間軸|Medical timeline)$/.test(r.querySelector('h3')?.textContent.trim()||''));if(!head)return;
 if(head.nextElementSibling?.matches?.('[data-pd-hk]'))return;
 const rs=owned('health_records'),cnt={};for(const r of rs){const k=pdHkKind(r);cnt[k]=(cnt[k]||0)+1}
 const kinds=Object.keys(labelKind).filter(k=>cnt[k]);if(kinds.length<2)return;const cur=pdHk();
 const chip=(k,label,n)=>'<button type="button" class="pd-hk-chip" data-pd-act="hk" data-pd-id="'+esc(k)+'" aria-pressed="'+(cur===k)+'">'+esc(label)+'<span class="pd-hk-n">'+n+'</span></button>';
 const w=pdEl('div','pd-hk');w.dataset.pdHk='';w.setAttribute('role','group');w.setAttribute('aria-label',pdT('依類型篩選醫療時間軸','Filter the medical timeline by type'));
 w.innerHTML=chip('all',pdT('全部','All'),rs.length)+kinds.map(k=>chip(k,pdT(labelKind[k],({visit:'Visit',weight:'Weight',vaccine:'Vaccine',test:'Test',other:'Other'})[k]||k),cnt[k])).join('');head.after(w);
 const on=w.querySelector('[aria-pressed=true]');if(on&&on.offsetLeft+on.offsetWidth>w.clientWidth)w.scrollLeft=on.offsetLeft-16}
{const base=pdAct;pdAct=async function(a,id){if(a==='hk'){const sc=document.getElementById('screen'),y=sc?.scrollTop||0;pdHk();PD_HK.kind=Object.prototype.hasOwnProperty.call(labelKind,id)?id:'all';render();if(sc)sc.scrollTop=y;
  setTimeout(()=>{const t=document.querySelector('#screen [data-pd-hk] [aria-pressed=true]');if(t)t.focus({preventScroll:true})},0);return}return base.call(this,a,id)}}
/* A4 */
const PD_SET_IC={retentionSettings:'repeat',restoreGuest:'folder',premium:'tag'};
function pdSetAlign(m){if(!m.querySelector(':scope>[data-settings-group]'))return;
 for(const b of m.querySelectorAll('button.button.wide.outline,button.button.wide.secondary')){if(b.querySelector('.pd-ic')||b.closest('[data-pd-link]'))continue;
  const n=PD_SET_IC[b.dataset.action]||(/^(計畫與紀錄檢查|Plan (and|&) record check)/.test(b.textContent.trim())?'clipboard':'');if(!n)continue;
  const i=pdEl('span','pd-ic');i.dataset.ic=n;i.setAttribute('aria-hidden','true');b.prepend(i)}
 /* 持續改良 1: 「完成紀錄保留設定（目前關閉）」 broke mid-word at 320 (「設／定（目前關閉）」); the status becomes its own small line. */
 for(const b of m.querySelectorAll('[data-action=retentionSettings]:not([data-pd-st])')){const t=[...b.childNodes].find(n=>n.nodeType===3&&/（[^（）]+）\s*$/.test(n.nodeValue));if(!t)continue;
  const mm=t.nodeValue.match(/^(.*?)（([^（）]+)）\s*$/);t.nodeValue=mm[1];const sub=pdEl('span','pd-st');sub.textContent=mm[2];b.append(sub);b.dataset.pdSt=''}
 for(const row of m.querySelectorAll('.section-row')){const h3=row.querySelector(':scope>h3'),link=row.querySelector(':scope>.mini-link');if(!h3||!link||getComputedStyle(h3).position!=='absolute')continue;
  let top=row;while(top.parentElement&&top.parentElement!==m)top=top.parentElement;const h=top.previousElementSibling;
  if(!h?.matches?.('h3.settings-group')||top.firstElementChild!==row&&!top.firstElementChild?.contains(row))continue;
  const hs=getComputedStyle(h),ts=getComputedStyle(top),gap=Math.max(parseFloat(hs.marginBottom)||0,parseFloat(ts.marginTop)||0);
  const mt=Math.round(-(h.offsetHeight+gap)+(h.offsetHeight-row.offsetHeight)/2)+'px';if(row.style.marginTop!==mt)row.style.marginTop=mt;row.classList.add('pd-lift');
  const pr=(link.offsetWidth+8)+'px';if(h.style.paddingRight!==pr)h.style.paddingRight=pr;
  /* C200-135: the lifted link keeps a 44px tap box, so it reaches above the heading; keep 8px from the button above (Boss 12/01) */
  const prev=h.previousElementSibling,lr=link.getBoundingClientRect();if(prev&&lr.height>0&&prev.getBoundingClientRect().height>0){const need=prev.getBoundingClientRect().bottom+8-lr.top;
   if(need>0.5)h.style.marginTop=((parseFloat(getComputedStyle(h).marginTop)||0)+Math.ceil(need))+'px'}}}
/* A5 */
function pdNotesSolo(s){if(meta.tab!=='home')return;const row=s.querySelector(':scope>[data-pd-notes]'),head=s.querySelector(':scope>.heading'),sw=head?.querySelector(':scope>.pet-switch'),btn=row?.querySelector('[data-action=r18Notes]');if(!row||!btn)return;
 const vis=e=>!!e&&e.getClientRects().length>0,others=[...s.children].filter(c=>c!==row&&c.dataset.pdBlk==='pins'&&vis(c));
 const solo=!!head&&!!sw&&!others.length&&row.nextElementSibling===head;
 row.classList.toggle('pd-notes-solo',solo);head?.classList.toggle('pd-notes-room',solo);
 /* solo = round icon button, not a text link: drop .mini-link so the link-underline rule does not apply */
 if(solo&&btn.classList.contains('mini-link')){btn.classList.remove('mini-link');btn.dataset.pdWasLink='1'}else if(!solo&&btn.dataset.pdWasLink){btn.classList.add('mini-link');delete btn.dataset.pdWasLink}
 if(!solo){if(btn.style.cssText)btn.style.cssText='';return}
 if(!btn.getAttribute('aria-label'))btn.setAttribute('aria-label',pdT('記事本與備忘','Notes & memos'));
 const hr=head.getBoundingClientRect(),swr=sw.getBoundingClientRect(),rr=row.getBoundingClientRect();
 const z=parseFloat(getComputedStyle(row).zoom)||1; /* rects are on-screen px, the style below is scaled again by 閱讀輔助's text size */
 const right=Math.round((hr.right-swr.left)/z+8),top=Math.round((swr.top-rr.top+(swr.height-44*z)/2)/z);
 const css='right:'+right+'px;top:'+top+'px';if(btn.style.cssText.replace(/\s/g,'')!==css.replace(/\s/g,'')+';')btn.style.cssText=css}
/* #12 */
let PD_SYNC={uid:'',at:0,err:''};
{const base=loadCloud;loadCloud=async function(...a){const uid=meta.user?.id||'';try{const r=await base.apply(this,a);PD_SYNC={uid:meta.user?.id||uid,at:Date.now(),err:''};return r}catch(e){PD_SYNC={uid,at:PD_SYNC.uid===uid?PD_SYNC.at:0,err:String(e?.message||e||'')};throw e}}}
function pdSyncText(){if(meta.mode!=='cloud'||PD_SYNC.uid!==(meta.user?.id||''))return '';
 const t=PD_SYNC.at?new Date(PD_SYNC.at):null,hm=t?String(t.getHours()).padStart(2,'0')+':'+String(t.getMinutes()).padStart(2,'0'):'';
 const day=t?(localDate(t)===localDate()?pdT('今天 ','Today '):localDate(t)+' '):'';
 if(PD_SYNC.err)return pdT('上次讀取沒有成功'+(t?'（最後成功：'+day+hm+'）':'')+'，資料還在；按「重新讀取」再試一次。','The last refresh failed'+(t?' (last success: '+day+hm+')':'')+'. Your records are safe; tap Refresh to try again.');
 return t?pdT('最後同步：'+day+hm,'Last synced: '+day+hm):''}
function pdSyncNote(m){const b=m.querySelector('[data-action=syncNow]');if(!b)return;const txt=pdSyncText();let n=m.querySelector('[data-pd-sync]');
 if(!txt){n?.remove();return}if(!n){n=pdEl('p','caption pd-sync');n.dataset.pdSync='';n.setAttribute('role','status');b.after(n)}
 /* compare with what was last written here, not with what is shown: English turns 19:22 into 7:22 PM, and writing it back each time never ends */
 if(n._pdRaw!==txt){n._pdRaw=txt;n.textContent=txt}n.classList.toggle('pd-sync-err',!!PD_SYNC.err)}
/* #13 */
function pdLoginWhy(m){if(meta.mode==='cloud'||m.querySelector('[data-pd-login-why]'))return;const h=[...m.querySelectorAll(':scope>h3[data-settings-group]')].find(x=>/^(登入與帳號|Sign-in and account)$/.test(x.textContent.trim()));if(!h)return;
 const p=pdEl('p','caption pd-login-why');p.dataset.pdLoginWhy='';p.textContent=pdT('本機試用不用帳號；登入後才能在多台裝置看到同一份資料。','The local trial needs no account; sign in to see the same records on more than one device.');h.after(p)}
{let q=false;const run=()=>{q=false;const s=document.getElementById('screen');
  if(s){try{pdHealthFilter(s)}catch(e){/* layout only */}try{pdNotesSolo(s)}catch(e){/* layout only */}}
  for(const m of document.querySelectorAll('.modal')){try{pdSetAlign(m)}catch(e){/* layout only */}try{pdSyncNote(m)}catch(e){/* layout only */}try{pdLoginWhy(m)}catch(e){/* layout only */}}};
 new MutationObserver(()=>{if(!q){q=true;queueMicrotask(run)}}).observe(document.body,{childList:true,subtree:true});addEventListener('resize',()=>{if(!q){q=true;queueMicrotask(run)}});run()}
(()=>{const s=document.createElement('style');s.dataset.pdR4b3='';s.textContent=
 '.pd-hk{display:flex;flex-wrap:nowrap;gap:8px;overflow-x:auto;scrollbar-width:none;margin:0 0 12px;padding:2px 1px;-webkit-overflow-scrolling:touch}.pd-hk::-webkit-scrollbar{display:none}'+
 '.pd-hk-chip{flex:0 0 auto;min-height:44px;padding:0 14px;border-radius:999px;border:1px solid var(--line);background:var(--paper);color:var(--ink);font:inherit;font-size:14px;font-weight:700;display:inline-flex;align-items:center;justify-content:center;gap:6px;white-space:nowrap}'+
 '.pd-hk-chip[aria-pressed=true]{background:var(--green);border-color:var(--green);color:var(--paper)}.pd-hk-n{font-size:12px;font-weight:600;opacity:.85}'+
 '.modal .section-row.pd-lift{position:relative;z-index:1;min-height:0}'+
 '.pd-notes-row.pd-notes-solo{position:relative;height:0;margin:0;z-index:2}'+
 '.pd-notes-solo>[data-action=r18Notes]{position:absolute;width:44px;height:44px;min-height:44px;padding:0;border:1.5px solid var(--green);border-radius:50%;background:var(--paper);font-size:0;display:grid;place-items:center;text-decoration:none}'+
 '.pd-notes-solo>[data-action=r18Notes]>.pd-ic{width:20px;height:20px;margin:0;font-size:16px;color:var(--green)}'+
 '.heading.pd-notes-room>.pet-switch{margin-inline-start:52px}'+
 '.pd-sync{margin:6px 0 0;text-align:center}.pd-sync.pd-sync-err{color:var(--red,#b3261e)}.pd-login-why{margin:0 0 8px}';
 document.head.append(s)})();
/* ======================= 連線恢復重新確認＋雲端沒收下的內容留草稿（2026-11-28，GPT 審查意見；不改產品規則） =======================
   雲端模式：恢復連線時，若沒有開著的表單就自動重新讀取雲端（毛孩封存狀態、權益之後接 v45 也在這裡更新）；有表單開著就只提示，不打斷輸入。
   雲端沒收下的表單內容（離線、權限或上限被擋）先存在這台手機，下次開同一張表單時可以一鍵填回；成功保存後自動清掉。不保存密碼、驗證碼與檔案。 */
const PD_UNSAVED_SKIP=/^(login|verify|account|delete|restore|import|avatarUpload|r22Pin|password)/i;
const PD_UNSAVED_DAYS=7;
function pdUnsavedKey(form){return 'pawdays-unsaved:'+JSON.stringify([meta.user?.id||null,currentPet()?.id||null,form.dataset.form])}
function pdFormValues(form){return [...form.querySelectorAll('input[name],select[name],textarea[name]')].filter(e=>!['password','file','hidden','submit','button'].includes(e.type)&&!/otp|code|token/i.test(e.name)).map(e=>[e.name,e.type==='checkbox'||e.type==='radio'?(e.checked?e.value||'on':null):e.value,e.type])}
function pdKeepUnsaved(form){if(meta.mode!=='cloud'||!form?.dataset?.form||PD_UNSAVED_SKIP.test(form.dataset.form))return false;const v=pdFormValues(form);if(!v.some(([,x,t])=>x&&t!=='checkbox'&&t!=='radio'))return false;
 try{localStorage.setItem(pdUnsavedKey(form),JSON.stringify({at:Date.now(),v}));return true}catch{return false}}
function pdReadUnsaved(form){try{const k=pdUnsavedKey(form),d=JSON.parse(localStorage.getItem(k)||'null');if(!d)return null;if(Date.now()-d.at>PD_UNSAVED_DAYS*864e5){localStorage.removeItem(k);return null}return d}catch{return null}}
function pdDropUnsaved(form){try{localStorage.removeItem(pdUnsavedKey(form))}catch{/* 只是草稿 */}}
function pdFillUnsaved(form,d){for(const [name,val,type] of d.v){const els=[...form.querySelectorAll('[name="'+CSS.escape(name)+'"]')];for(const e of els){if(type==='checkbox'||type==='radio')e.checked=val!=null&&(e.value||'on')===val;else if(e.type===type||e.tagName!=='INPUT'){e.value=val??'';e.dispatchEvent(new Event('input',{bubbles:true}))}}}}
function pdOfferUnsaved(form){if(meta.mode!=='cloud'||form.dataset.pdUnsavedSeen||!form.dataset.form||PD_UNSAVED_SKIP.test(form.dataset.form))return;form.dataset.pdUnsavedSeen='1';const d=pdReadUnsaved(form);if(!d)return;
 const n=pdEl('div','card-note pd-unsaved');n.dataset.pdUnsaved='';n.setAttribute('role','status');
 n.innerHTML='<span>'+esc(pdT('上次有一筆沒存進雲端的內容，還留在這台手機。','Something from last time didn’t reach the cloud and is still on this phone.'))+'</span><span class="pd-unsaved-acts"><button type="button" class="button secondary" data-pd-unsaved="fill">'+esc(pdT('填回','Fill in'))+'</button><button type="button" class="mini-link" data-pd-unsaved="drop">'+esc(pdT('不要了','Discard'))+'</button></span>';
 n.addEventListener('click',ev=>{const b=ev.target.closest('[data-pd-unsaved]');if(!b)return;if(b.dataset.pdUnsaved==='fill'){pdFillUnsaved(form,d);toast(pdT('已填回，確認後再按儲存','Filled in. Check it, then save.'))}else pdDropUnsaved(form);n.remove()});
 form.prepend(n)}
{const base=handleSubmit;handleSubmit=async function(form,...a){
 try{const r=await base.call(this,form,...a);if(form?.dataset?.form)pdDropUnsaved(form);return r}
 catch(error){if(pdKeepUnsaved(form)&&error&&typeof error.message==='string'&&!error.pdKept){error.pdKept=true;error.message=pdT('這筆沒有存進雲端：','Not saved to the cloud: ')+(pdIsEn()?PawDaysEnglishNative.translate(error.message):error.message)+pdT('。內容已先留在這台手機，連線或重新讀取後再按一次儲存。',' Your input is kept on this phone; reconnect or refresh, then save again.')}throw error}}}
new MutationObserver(()=>{for(const f of document.querySelectorAll('.modal form[data-form]:not([data-pd-unsaved-seen])'))pdOfferUnsaved(f)}).observe(document.body,{childList:true,subtree:true});
let pdOnlineTimer=0;
window.addEventListener('online',()=>{if(meta.mode!=='cloud')return;clearTimeout(pdOnlineTimer);pdOnlineTimer=setTimeout(async()=>{
 if(meta.mode!=='cloud'||navigator.onLine===false)return;
 if(meta.modal||meta.busy||document.querySelector('.modal form[data-form]')){toast(pdT('連線恢復了；表單存好後，按「立即重新讀取雲端紀錄」確認方案與封存狀態','Back online. After saving, tap “Refresh cloud records” to recheck your plan and archived pets.'));return}
 try{await loadCloud();toast(pdT('連線恢復，已重新讀取雲端；方案與封存狀態是最新的','Back online. Cloud records, plan and archived pets are up to date.'))}catch{toast(pdT('連線恢復，但重新讀取沒成功；請到設定按「立即重新讀取雲端紀錄」','Back online, but the refresh failed. Tap “Refresh cloud records” in Settings.'),'error')}},1200)});
(()=>{const s=document.createElement('style');s.textContent='.pd-unsaved{display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:8px;margin:0 0 12px}.pd-unsaved-acts{display:flex;align-items:center;gap:8px}.pd-unsaved-acts .button{min-height:44px;padding:0 16px}.pd-unsaved-acts .mini-link{min-height:44px}';document.head.append(s)})();
/* Round 5 batch 1 (11/28) #14: every two-tap delete looks and behaves the same — armed style, spoken hint, 5 s auto-cancel, tap elsewhere or Esc cancels.
   Each action keeps its own confirmation wording. */
const PD_ARM_ACTS=new Set(['recordDelete','diaryDelete','photoDelete','routineDelete','voiceDelete','ftDelete']);
const PD_ARM_ORIG=new WeakMap();let pdArmBtn=null,pdArmTimer=0;
function pdLive(msg){let r=document.getElementById('pd-live');if(!r){r=document.createElement('div');r.id='pd-live';r.className='pd-sr';r.setAttribute('role','status');r.setAttribute('aria-live','polite');(document.querySelector('.phone')||document.body).append(r)}
 r.textContent='';setTimeout(()=>{r.textContent=msg},40)}
function pdDisarm(b,say){clearTimeout(pdArmTimer);if(pdArmBtn===b)pdArmBtn=null;if(!b)return;const o=PD_ARM_ORIG.get(b);
 if(b.dataset.confirm==='1'){delete b.dataset.confirm;if(o){b.innerHTML=o.html;o.label==null?b.removeAttribute('aria-label'):b.setAttribute('aria-label',o.label)}}
 b.classList.remove('pd-armed');if(say&&b.isConnected)pdLive(say)}
document.addEventListener('click',ev=>{const b=ev.target.closest?.('[data-action]');
 if(pdArmBtn&&!(b&&b===pdArmBtn))pdDisarm(pdArmBtn,pdT('已取消刪除','Delete canceled'));
 if(b&&PD_ARM_ACTS.has(b.dataset.action)&&b.dataset.confirm!=='1')PD_ARM_ORIG.set(b,{html:b.innerHTML,label:b.getAttribute('aria-label')})},true);
document.addEventListener('keydown',ev=>{if(ev.key==='Escape'&&pdArmBtn){pdDisarm(pdArmBtn,pdT('已取消刪除','Delete canceled'));ev.stopPropagation()}},true);
{const base=handleAction;handleAction=async function(action,...a){const r=await base.call(this,action,...a);
 if(PD_ARM_ACTS.has(action)){const b=[...document.querySelectorAll('[data-action='+action+'][data-confirm="1"]')].find(x=>x.isConnected&&x.offsetParent);
  if(b&&b!==pdArmBtn){if(pdArmBtn)pdDisarm(pdArmBtn);pdArmBtn=b;b.classList.add('pd-armed');const t=b.textContent.trim();b.setAttribute('aria-label',t);
   pdLive(pdT('再按一次就會刪除；5 秒內沒按會自動取消','Tap again to delete. It cancels by itself in 5 seconds.'));
   pdArmTimer=setTimeout(()=>{if(pdArmBtn===b)pdDisarm(b,pdT('已自動取消刪除','Delete canceled'))},5000)}}
 return r}}
(()=>{const s=document.createElement('style');s.textContent='.pd-sr{position:absolute!important;width:1px!important;height:1px!important;overflow:hidden!important;clip-path:inset(50%)!important;white-space:nowrap!important;margin:-1px!important;padding:0!important;border:0!important}'+
 ':is(.pd-armed,[data-action=memorialWordDelete][data-armed]){background:#fbe3da!important;color:#8a3f2f!important;border:2px solid #9a503f!important;font-weight:800!important;white-space:normal!important;height:auto!important;min-height:44px;line-height:1.35}'+
 '[data-theme=dark] :is(.pd-armed,[data-action=memorialWordDelete][data-armed]){background:#5b302a!important;color:#ffd2bb!important;border-color:#ffb59a!important}'+
 '@media (prefers-color-scheme:dark){:root:not([data-theme=light]) :is(.pd-armed,[data-action=memorialWordDelete][data-armed]){background:#5b302a!important;color:#ffd2bb!important;border-color:#ffb59a!important}}'+
 '@media (prefers-reduced-motion:no-preference){.pd-armed{animation:pdArm .25s ease-out}}@keyframes pdArm{from{transform:scale(.97)}to{transform:none}}';document.head.append(s)})();
/* Round 5 batch 2 (11/28)
   #3 delete toasts all read 「已刪除…」; #7 danger colours are CSS variables (same look);
   #14 after a confirmed delete, focus lands on the sheet title or page heading instead of nowhere;
   #20 care routines in today's list can be 「今天先略過」 on this phone only — the routine itself is never changed. */
{const base=toast;toast=function(msg,...a){if(typeof msg==='string')msg=msg.replace(/^日記已刪除/,'已刪除日記').replace(/^照片已刪除/,'已刪除照片').replace(/^錄音已刪除/,'已刪除錄音');return base.call(this,msg,...a)}}
function pdFocusAfterDelete(){const a=document.activeElement;if(a&&a!==document.body&&a.isConnected&&a.offsetParent)return;
 const t=document.querySelector('.modal .modal-top h3')||document.getElementById('pd-page-h1');if(!t)return;if(!t.hasAttribute('tabindex'))t.setAttribute('tabindex','-1');try{t.focus({preventScroll:true})}catch{}}
function pdSkipKey(t){return 'pawdays-skip:'+JSON.stringify([meta.mode,meta.user?.id||null,currentPet()?.id||null,t.recordId,t.slot??null,localDate()])}
function pdSkipped(t){try{return localStorage.getItem(pdSkipKey(t))==='1'}catch{return false}}
{const base=todayTasks;todayTasks=function(...a){const tasks=base.apply(this,a),order={overdue:0,pending:1,skipped:2,done:3};
 for(const t of tasks)if(t.id.startsWith('routine:')&&t.state!=='done'&&pdSkipped(t)){t.state='skipped';t.pdSkip=true}
 return tasks.sort((x,y)=>order[x.state]-order[y.state]||x.sort.localeCompare(y.sort)||x.id.localeCompare(y.id))}}
{const base=todayTaskEntry;todayTaskEntry=function(t,...a){const html=base.call(this,t,...a);if(!t.id.startsWith('routine:')||t.state==='done')return html;
 const on=t.state==='skipped',btn='<button type="button" class="mini-button secondary pd-skip" data-action="pdRoutineSkip" data-id="'+esc(t.recordId)+'" data-slot="'+esc(t.slot??'')+'" aria-pressed="'+on+'" aria-label="'+esc(t.label+pdT(on?' 取消今天略過':' 今天先略過',on?': undo skip for today':': skip for today'))+'">'+esc(on?pdT('取消略過','Undo skip'):pdT('今天先略過','Skip today'))+'</button>';
 return html.replace(/<\/div>$/,btn+'</div>')}}
{const base=handleAction;handleAction=async function(action,...a){
 if(action==='pdRoutineSkip'){const id=a[0],slotRaw=a[1]==null?'':String(a[1]);if(!id)return;const b=document.activeElement,t={recordId:id,slot:slotRaw===''?null:Number(slotRaw)},k=pdSkipKey(t);
  let on=false;try{on=localStorage.getItem(k)==='1';on?localStorage.removeItem(k):localStorage.setItem(k,'1')}catch{toast(pdT('這台手機無法記住略過狀態','This phone can’t remember the skip'));return}
  const inSheet=Boolean(b.closest?.('.modal'));render();if(inSheet&&document.querySelector('.modal .all-tasks'))refreshTodayTasksModal();
  const msg=on?pdT('已取消略過，回到待辦','Skip undone — back on the list'):pdT('今天先略過，日期不變，明天會再列在待辦','Skipped for today. The date stays the same; it’ll be on the list again tomorrow');toast(msg);pdLive(msg);
  const sel='[data-action=pdRoutineSkip][data-id="'+CSS.escape(id)+'"][data-slot="'+CSS.escape(slotRaw||'')+'"]',nb=(inSheet?document.querySelector('.modal '+sel):null)||document.querySelector(sel);if(nb)nb.focus({preventScroll:true});else pdFocusAfterDelete();return}
 const armed=PD_ARM_ACTS.has(action)&&document.querySelector('[data-action='+action+'][data-confirm="1"]');
 const r=await base.call(this,action,...a);
 if(armed&&!armed.isConnected)setTimeout(pdFocusAfterDelete,0);
 return r}}
/* Round 5 batch 3 (11/28)
   #4 supplies use the same two-step delete as records (no system confirm(); the ledger is GPT's);
   #15 cloud delete failures for photos and diary entries read in plain words and say nothing was removed;
   #17 local-trial deletes (records, diary, care routines, supplies) can be undone for 5 seconds; cloud and photos/recordings are not offered;
   #19 home shows one line for the other pets' open tasks (2+ pets only), tapping switches pet;
   #21 補登 starts from the minutes of the last entry of the same kind. (#22 lead days already drive supply reminders; the 7-day 「快過期」 badge is unchanged.) */
PD_ARM_ACTS.add('r21SupDel');
/* the supply sheet keeps its own 「再按一次」 state; when our 5 s / Esc / tap-elsewhere cancel fires, clear it too so one tap never deletes */
{const base=pdDisarm;pdDisarm=function(b,...a){if(b?.dataset?.action==='r21SupDel'&&typeof r21Live==='object')r21Live.confirm='';return base.call(this,b,...a)}}
/* the old list link (removed from the list in batch 21) used a system confirm(); any leftover call now opens the edit sheet, where delete is two-step */
SUP_ACTIONS.supplyDelete=id=>SUP_ACTIONS.supplyEdit(id);
function pdDelErr(msg){const m=String(msg||'');
 if(/離線|offline/i.test(m))return pdT('手機現在沒有網路，這次沒有刪除；連上網路後再按一次','You are offline. Nothing was deleted; try again once connected.');
 if(/Failed to fetch|NetworkError|Load failed|network|timeout|逾時/i.test(m))return pdT('連不上雲端，這次沒有刪除，內容都還在；稍後再按一次','Could not reach the cloud. Nothing was deleted; try again shortly.');
 if(/JWT|expired|401|session|登入/i.test(m))return pdT('登入已經過期，這次沒有刪除；重新登入後再試','Your sign-in expired. Nothing was deleted; sign in again and retry.');
 if(/row-level security|permission|42501|403|not allowed|權限/i.test(m))return pdT('你沒有刪除這筆的權限（可能是家人建立的），內容沒有變動','You cannot delete this one (it may belong to a family member). Nothing changed.');
 if(/其他資料操作|busy/.test(m))return pdT('上一個動作還在處理，等一下再按一次','The last action is still running; try again in a moment.');
 return pdT('這次沒有刪除成功，內容都還在；稍後再試','The delete did not finish. Everything is still there; try again later.')}
const PD_UNDO_ACTS=new Set(['recordDelete','diaryDelete','routineDelete','r21SupDel']);
function pdSnap(){const o={};for(const k of TABLES)o[k]=meta.state[k];return JSON.stringify(o)}
/* id139 (12/17): the undo stays 5 seconds; every visible line about it says 5 seconds (H25 / UX S4 copy) */
const PD_UNDO_MS=5000;let pdUndoTimer=0;
function pdUndoHide(){clearTimeout(pdUndoTimer);document.getElementById('pd-undo')?.remove()}
function pdUndoOffer(before,after,sup){pdUndoHide();const w=pdEl('div','pd-undo');w.id='pd-undo';const b=pdEl('button','pd-undo-btn');b.type='button';b.textContent='↩︎ '+pdT('復原剛剛的刪除（5 秒內）','Undo that delete (5 s)');w.append(b);
 ([...document.querySelectorAll('.modal-backdrop')].filter(x=>!x.closest('[inert]')).pop()||document.querySelector('.phone')||document.body).append(w);pdLive(pdT('5 秒內可以按「復原剛剛的刪除」','You can undo within 5 seconds'));
 b.addEventListener('click',()=>{pdUndoHide();if(meta.mode!=='guest'||pdSnap()!==after){toast(pdT('之後資料又有變動，這次無法復原','Something changed since; this cannot be undone'),'warning');return}
  const o=JSON.parse(before);for(const k of TABLES)meta.state[k]=o[k];try{saveGuest()}catch(e){toast(e.message||String(e),'error');return}
  render();if(sup&&document.querySelector('.modal [data-action=supplyAdd]'))SUP_ACTIONS.supplyOpen();toast(pdT('已復原','Restored'),'success');pdLive(pdT('已復原','Restored'))});
 pdUndoTimer=setTimeout(pdUndoHide,PD_UNDO_MS)}
{const base=handleAction;handleAction=async function(action,...a){
 if(action==='pdOtherPet')return base.call(this,'choosePet',...a);
 const undo=meta.mode==='guest'&&PD_UNDO_ACTS.has(action)&&document.querySelector('[data-action='+action+'][data-confirm="1"]');
 const before=undo?pdSnap():null,cloudDel=meta.mode==='cloud'&&(action==='photoDelete'||action==='diaryDelete');
 let r;try{r=await base.call(this,action,...a)}
 catch(e){if(cloudDel&&!e?.pdPlain){const raw=e?.message||String(e),lead=action==='diaryDelete'?pdT('日記沒有刪除，照片也都還在。','The journal entry was not deleted and its photos are safe. '):'';throw Error(lead+pdDelErr(raw))}throw e}
 if(undo){const after=pdSnap();if(after!==before)pdUndoOffer(before,after,action==='r21SupDel')}
 return r}}
function pdLastMinutes(pet,kind){const rows=(meta.state.walk_sessions||[]).filter(r=>r.pet_id===pet?.id&&activityOf(r)===kind&&Number(r.duration_seconds)>=60).sort((x,y)=>String(y.started_at).localeCompare(String(x.started_at)));
 return rows.length?Math.min(600,Math.max(1,Math.round(Number(rows[0].duration_seconds)/60))):null}
function pdPrefill(f,pet){const kind=f.elements.activity_type?.value,n=pdLastMinutes(pet,kind),min=f.elements.minutes;if(!min)return;let hint=f.querySelector('[data-pd-prefill]');
 if(n){min.value=String(n);f.dataset.pdAutoMin=String(n);if(!hint){hint=pdEl('p','caption');hint.dataset.pdPrefill='';f.querySelector('.quick-minutes')?.after(hint)}
  hint.textContent=pdT('已帶入上次「'+(ACTIVITY[kind]?.[1]||'')+'」的 '+n+' 分鐘，可以改','Filled in '+n+' min from your last one; change it if needed')}
 else{hint?.remove();if(f.dataset.pdAutoMin){min.value='20';f.dataset.pdAutoMin='20'}}}
{const base=activityModal;activityModal=function(...a){const r=base.apply(this,a),pet=currentPet(),f=document.querySelector('.modal form[data-form=activityManual]');
 if(f){const m=f.closest('.modal');pdR3Keep(m,()=>pdPrefill(f,pet));
  f.elements.activity_type?.addEventListener('change',()=>{if(f.dataset.pdAutoMin&&f.elements.minutes.value===f.dataset.pdAutoMin)pdPrefill(f,pet)})}
 return r}}
function pdOthers(s){const old=s.querySelector('[data-pd-others]');let html='';
 if(meta.tab==='home'){const cur=currentPet(),ps=(meta.state.pets||[]).filter(p=>!isMemorialPet(p));
  if(cur&&ps.length>=2){const saved=meta.currentPet,items=[];
   try{for(const q of ps){if(q.id===cur.id)continue;meta.currentPet=q.id;const t=todayTasks(),od=t.filter(x=>x.state==='overdue').length,n=od+t.filter(x=>x.state==='pending').length;items.push([q,n,od,t.length])}}
   finally{meta.currentPet=saved}
   html=items.map(([q,n,od,all])=>'<button type="button" class="pd-other" data-action="pdOtherPet" data-id="'+esc(q.id)+'">'+(q.species==='cat'?'🐱':'🐶')+' '+esc(q.name)+' · '+esc(pdIsArchived(q)?pdT('已封存・只能看','archived · view only'):od?pdT(od+' 件逾時','overdue '+od):n?pdT(n+' 件待辦',n+' to do'):all?pdT('今日待辦已完成','today’s to-dos done'):pdT('今天沒有待辦','nothing due today'))+'</button>').join('')}}
 if(!html){old?.remove();return}
 if(old&&old.dataset.pdHtml===html)return;
 const w=old||pdEl('div','pd-others');w.dataset.pdOthers='';w.dataset.pdBlk='pet';w.setAttribute('role','group');w.setAttribute('aria-label',pdT('其他毛孩今天','Other pets today'));w.dataset.pdHtml=html;
 w.innerHTML='<span class="pd-others-t">'+esc(pdT('其他毛孩','Others'))+'</span>'+html;
 if(!old){const pet=s.querySelector('.pet-overview');if(pet)pet.after(w);else s.prepend(w)}}
{let q=false;const run=()=>{q=false;const s=document.querySelector('#screen');if(s)try{pdOthers(s)}catch(e){/* summary only; never block the app */}};
 new MutationObserver(()=>{if(!q){q=true;queueMicrotask(run)}}).observe(document.body,{childList:true,subtree:true});run()}
(()=>{const s=document.createElement('style');s.textContent='.pd-undo{position:fixed;z-index:91;left:50%;transform:translateX(-50%);bottom:calc(150px + env(safe-area-inset-bottom));max-width:calc(100vw - 32px)}'+
 '.pd-undo-btn{min-height:44px;padding:10px 18px;border-radius:22px;border:2px solid #9db5a4;background:#25392d;color:#fff;font-size:14px;font-weight:800;box-shadow:0 8px 20px #10251f40}'+
 '.pd-others{display:flex;flex-wrap:wrap;align-items:center;gap:6px 8px;margin:10px 0 4px}.pd-others-t{font-size:12px;font-weight:700;color:var(--muted)}'+
 '.pd-other{min-height:44px;padding:8px 12px;border-radius:14px;border:1px solid var(--green);background:var(--paper);color:var(--ink);font-size:13px;font-weight:700;max-width:100%;overflow-wrap:anywhere;text-align:left}';document.head.append(s)})();
/* keep this style block last: test harnesses evaluate app.js and would call a trailing function value */
(()=>{const s=document.createElement('style');s.textContent=':root{--pd-danger-bg:#fbe3da;--pd-danger-fg:#8a3f2f;--pd-danger-line:#9a503f}'+
 '[data-theme=dark]{--pd-danger-bg:#5b302a;--pd-danger-fg:#ffd2bb;--pd-danger-line:#ffb59a}'+
 '@media (prefers-color-scheme:dark){:root:not([data-theme=light]){--pd-danger-bg:#5b302a;--pd-danger-fg:#ffd2bb;--pd-danger-line:#ffb59a}}'+
 ':is(.pd-armed,[data-action=memorialWordDelete][data-armed]),[data-theme=dark] :is(.pd-armed,[data-action=memorialWordDelete][data-armed]),:root:not([data-theme=light]) :is(.pd-armed,[data-action=memorialWordDelete][data-armed]){background:var(--pd-danger-bg)!important;color:var(--pd-danger-fg)!important;border-color:var(--pd-danger-line)!important}'+
 '.pd-skip{min-height:44px;margin-top:6px}'+
 '[data-pd-st]{flex-wrap:wrap}[data-pd-st] .pd-st{display:block;flex-basis:100%;font-size:.82em;font-weight:500;margin-top:2px;padding-inline-start:var(--pd-st-in,29px)}';document.head.append(s)})();
/* C100-092 (11/30): forms that save nothing no longer report 「未能儲存」 when they fail — same class as the 11/17 tool fix.
   The email sign-in form reads like the other sign-in forms (登入未完成); the lost poster, period summaries, trends and
   search read 操作失敗. Both prefixes already have English. Nothing else about the error changes. */
{const PD_NOSAVE={login:'登入未完成：',lostPoster:'操作失敗：',fundPeriod:'操作失敗：',activityPeriod:'操作失敗：',observationTrends:'操作失敗：',recordSearch:'操作失敗：'};let pdLastForm=null;
 document.addEventListener('submit',e=>{pdLastForm=e.target?.dataset?.form||null},true);
 const base=toast;toast=function(msg,...a){if(typeof msg==='string'&&msg.startsWith('未能儲存：')&&PD_NOSAVE[pdLastForm])msg=PD_NOSAVE[pdLastForm]+msg.slice(5);return base.call(this,msg,...a)}}
/* C200-001..005 (11/30): fixes from the C100 acceptance run.
   001 用藥打卡：「近 7 天有吃 0/7 天」reads as "didn't eat" when nothing was logged → 「近 7 天已記吃藥 0/7 天」; English comes from pdT directly.
   003/004 a raw English browser network error (alone, or after a Chinese toast prefix: module load, Failed to fetch, Load failed, NetworkError) becomes a plain Chinese reason.
   005 a rainbow (memorial) pet's 緊急與走失 sheet no longer offers the lost poster (the action itself already refuses). */
{const base=adherenceText;adherenceText=function(m){const t=base.call(this,m),r=/^近 (\d+) 天有吃 (\d+)\/(\d+) (次|天)$/.exec(t||'');if(!r)return t;const [,d,a,b,u]=r;
 return pdT('近 '+d+' 天已記吃藥 '+a+'/'+b+' '+u,u==='次'?'logged '+a+' of '+b+' dose'+(b==='1'?'':'s')+' in the last '+d+' days':'logged on '+a+' of '+b+' day'+(b==='1'?'':'s')+' in the last '+d+' days')}}
{const PD_NET=/(Failed to fetch dynamically imported module|error loading dynamically imported module|Importing a module script failed)[^]*$/i,PD_NET2=/(TypeError: )?(Failed to fetch|Load failed|NetworkError when attempting to fetch resource\.?)$/i;
 const base=toast;toast=function(msg,...a){if(typeof msg==='string'&&PD_NET.test(msg)&&/^\s*(TypeError: )?(Failed to fetch dynamically|error loading dynamically|Importing a module)/i.test(msg))msg=pdT('雲端元件沒有載入（可能沒網路或被封鎖），本機試用可繼續','The cloud component did not load (offline or blocked). Device-only mode still works.');else if(typeof msg==='string'&&/^\s*/.test(msg)&&PD_NET2.test(msg)&&!/[\u4e00-\u9fff]/.test(msg))msg=pdT('網路連不上，請稍後再試','Can’t reach the network. Try again later.');else if(typeof msg==='string'&&/[：:]\s*\S/.test(msg)){const i=msg.search(/[：:]/),head=msg.slice(0,i+1),tail=msg.slice(i+1).trim();
  if(/[一-鿿]/.test(head)&&PD_NET.test(tail))msg=head+pdT('雲端元件沒有載入（可能沒網路或被封鎖）','the cloud component did not load (offline or blocked)');
  else if(/[一-鿿]/.test(head)&&PD_NET2.test(tail))msg=head+pdT('網路連不上，請稍後再試','can’t reach the network, try again later')}
  return base.call(this,msg,...a)}}
{const base=emergencySheet;emergencySheet=function(...a){const r=base.apply(this,a),p=currentPet();if(p?.profile_details?.stopped_on)document.querySelectorAll('.modal [data-action=lostPoster]').forEach(b=>b.remove());return r}}
/* C200-021..030 (11/30, Boss approved B 今日快記少步驟): the 「記一筆」 sheet starts with 快記 rows — 喝水, 乾糧, 便便, 尿尿.
   One tap on a status saves it for the pet named at the top (now, this phone's time zone) through writeObservation, the same
   path as the full form (guest and cloud). Each row shows the same pet's last known entry. Nothing is saved for rows not tapped,
   so 未觀察 never turns into 0. A saved row offers 復原 in place. If the pet or account changed since the sheet opened, nothing is saved. */
/* C200-132: English says Drinking here too (Health, the vet pack and observation history already do). */
const PD_QL=[{key:'water',kind:'water',ic:'💧',zh:'喝水',en:'Drinking',ch:[['usual','正常','Usual'],['drank','有喝水','Drank'],['less','少','Less'],['more','多','More'],['none','沒喝','None']]},
 {key:'dry',kind:'appetite',food:'乾糧',ic:'🥣',zh:'乾糧',en:'Dry food',ch:[['finished','吃完','Finished'],['left','剩一些','Some left'],['refused','沒吃','Didn’t eat']]},
 {key:'stool',kind:'stool',ic:'💩',zh:'便便',en:'Poop',ch:[['formed','成形','Formed'],['soft','偏軟','Soft'],['liquid','水狀','Watery'],['hard','偏硬','Hard']]},
 {key:'urine',kind:'urine',ic:'🐾',zh:'尿尿',en:'Pee',ch:[['usual','正常','Usual'],['less','少','Less'],['more','多','More']]}];
const pdQlDone={},pdQlPend={};
function pdQlRetryErr(e){const m=String(e?.message||e);if(/重試|retry/i.test(m))return Error(m);return Error(m+pdT('（再點同一個狀態會重試同一筆，不會重複）',' (Tap the same choice again to retry the same entry; it won’t be duplicated.)'))}
function pdQlLabel(r,st){return r.ch.find(([k])=>k===st)?.[pdIsEn()?2:1]||st}
function pdQlMark(pk,c,row,day){const x={mode:c.mode,owner:c.owner,petId:c.petId,id:c.id,kind:c.kind,original:{...row},status:c.status,day:day||row?.occurred_on||localDate()};pdQlDone[pk]=x;meta.observationUndo={...x,batch:[x]}}
function pdQlRows(){let hidden=[];try{hidden=trackerPrefs().hidden||[]}catch{}return PD_QL.filter(r=>!hidden.includes(r.kind))}
function pdQlLast(r,pet){const x=observationRows(r.kind,pet).find(o=>observationKnown(o)&&(r.kind!=='appetite'||o.food_type===r.food));if(!x)return pdT('還沒有紀錄','No entry yet');
 const c=OBSERVATIONS[r.kind].choices.find(([k])=>k===x.status),st=r.ch.find(([k])=>k===observationChoice(x))?.[pdIsEn()?2:1]||c?.[1]||x.status;
 /* C200-084..085: logged today → say the time (「今天 10:00 已記：少」) so a second person doesn't log it again; in a shared cloud pet, also who logged it. */
 let who='';try{who=recorderSuffix(x)}catch{}
 if(x.occurred_on===localDate()){const d=new Date(x.occurred_at),hm=String(d.getHours()).padStart(2,'0')+':'+String(d.getMinutes()).padStart(2,'0');return pdT('今天 '+hm+'：','Today '+(typeof pdHm12==='function'?pdHm12(hm):hm)+': ')+st+who}
 return pdT('上次：','Last: ')+st+pdT('・',' · ')+pdAgo(x.occurred_at)+who}
/* C200-133: a 7-dot strip under each quick-log row (oldest → today): filled green = the first choice (正常／吃完／成形),
   amber = anything else, hollow = nothing logged that day. The screen reader hears the counts, not the dots. */
function pdQl7(r,pet){let rows=[];try{rows=observationRows(r.kind,pet).filter(o=>observationKnown(o)&&(r.kind!=='appetite'||o.food_type===r.food))}catch{return ''}
 const ok=r.ch[0][0],t=new Date();let g=0,a=0,n=0;const dots=[];
 for(let i=6;i>=0;i--){const d=new Date(t);d.setDate(t.getDate()-i);const day=localDate(d),xs=rows.filter(o=>o.occurred_on===day);
  const c=!xs.length?'':xs.every(o=>o.status===ok)?'ok':'alt';c==='ok'?g++:c?a++:n++;dots.push('<i class="pd-ql-d'+(c?' '+c:'')+'"></i>')}
 if(g+a===0)return '';
 /* C200-138: two or more days in a row (ending today or yesterday) that were not the first choice → 「連 N 天和平常不同」. It only counts records. */
 const cs=dots.map(d=>d.includes(' alt')?'a':d.includes(' ok')?'g':'-');let k=cs.length-1;if(cs[k]==='-')k--;let st=0;while(k>=0&&cs[k]==='a'){st++;k--}
 const full=st>=2?pdT('連 '+st+' 天和平常不同',st+' days in a row not '+r.ch[0][2].toLowerCase()):'',streak=st>=2?'<small class="pd-ql-streak" aria-hidden="true" data-full="'+esc(full)+'">'+esc(pdT('連 '+st+' 天不同',st+' days not '+r.ch[0][2].toLowerCase()))+'</small>':'';
 return '<span class="pd-ql-7" role="img" aria-label="'+esc(pdT('近 7 天：'+(r.kind==='water'?'正常或有喝水':r.ch[0][1])+' '+g+' 天、其他 '+a+' 天、沒記 '+n+' 天','Last 7 days: '+(r.kind==='water'?'usual or drank':r.ch[0][2].toLowerCase())+' '+g+', other '+a+', not logged '+n)+(full?pdT('；',' — ')+full:''))+'">'+dots.join('')+'</span>'+streak}
function pdIsEn(){try{return currentLocale()==='en'}catch{return false}}
function pdQlHtml(){const pet=currentPet();if(!pet||isMemorialPet(pet))return '';let ready=true;try{ready=observationsReady()}catch{}if(!ready)return '';
 const rows=pdQlRows();if(!rows.length)return '';
 return '<section class="pd-ql" data-pd-ql data-pd-ql-pet="'+esc(pet.id)+'" aria-label="'+esc(pdT('快記','Quick log'))+'"><div class="pd-ql-h"><strong>'+esc(pdT('快記','Quick log'))+'</strong><small>'+esc(pdT('點一下就記給「'+pet.name+'」','One tap logs for “'+pet.name+'”'))+'</small>'+pdQlProgress(pet,rows)+pdQlAllBtn(pet,rows)+'</div>'+pdQlPets(pet)+pdQlAgoHtml()+
  rows.map(r=>{let d=pdQlDone[pet.id+':'+r.key];const dr=d&&observationRows(d.kind,pet).find(o=>o.id===d.id);if(d&&(d.day!==localDate()||!dr)){delete pdQlDone[pet.id+':'+r.key];d=null}
   /* C200-139: an entry added for an earlier day (「其他時間」 later than now = yesterday, or 「2 小時前」 just after midnight) keeps its own
      復原 under the name, and the choices stay so today can still be logged. */
   const past=d&&dr.occurred_on!==localDate(),pastTxt=past?pdT('已補記'+(dr.occurred_on===localDate(new Date(Date.now()-864e5))?'昨天':' '+pdMd(dr.occurred_on))+'：','Added for '+(dr.occurred_on===localDate(new Date(Date.now()-864e5))?'yesterday':pdMdL(dr.occurred_on))+': ')+(r.ch.find(([k])=>k===d.status)?.[pdIsEn()?2:1]||''):'';
   if(past)d=null;
   return '<div class="pd-ql-row" data-pd-ql-row="'+r.key+'"><div class="pd-ql-k"><b><span aria-hidden="true">'+r.ic+'</span> '+esc(pdT(r.zh,r.en))+'</b><small data-pd-ql-last>'+esc(past?pastTxt:d?pdT('已記：','Logged: ')+(r.ch.find(([k])=>k===d.status)?.[pdIsEn()?2:1]||''):pdQlLast(r,pet))+'</small>'+(past?'<button type="button" class="mini-button pd-ql-undo pd-ql-undo-past" data-pd-act="qlUndo" data-pd-id="'+r.key+'" aria-label="'+esc(pdT('復原補記的','Undo the added ')+pdT(r.zh,r.en))+'">'+esc(pdT('復原','Undo'))+'</button>':'')+pdQl7(r,pet)+'</div><div class="pd-ql-ch" data-n="'+r.ch.length+'">'+
   (d?'<button type="button" class="mini-button pd-ql-undo" data-pd-act="qlUndo" data-pd-id="'+r.key+'">'+esc(pdT('復原','Undo'))+'</button>':
   r.ch.map(([k,z,e])=>'<button type="button" class="mini-button pd-ql-b" data-pd-act="ql" data-pd-id="'+r.key+':'+k+'">'+esc(pdT(z,e))+'</button>').join(''))+'</div></div>'}).join('')+'</section>'}
/* C200-051..054: with 2+ living pets, name chips under 快記 switch the pet without leaving 「記一筆」. Switching goes through
   changePet (so an open activity timer still blocks it) and rebuilds the sheet for the new pet; nothing is saved by switching. */
function pdQlPets(pet){const ps=(meta.state.pets||[]).filter(x=>!isMemorialPet(x));if(ps.length<2)return '';
 return '<div class="pd-ql-pets" role="group" aria-label="'+esc(pdT('換毛孩','Switch pet'))+'">'+ps.map(x=>'<button type="button" class="mini-button pd-ql-pet'+(x.id===pet.id?' on':'')+'" data-pd-act="qlPet" data-pd-id="'+esc(x.id)+'" aria-pressed="'+(x.id===pet.id)+'">'+esc(x.name)+pdQlLeft(x)+'</button>').join('')+'</div>'}
/* C200-115: each pet chip says how many quick-log rows are still unlogged today (「還差 3」/「記完了」), so with several pets you
   can see who still needs logging without switching. */
function pdQlLeft(x){let n=0;try{n=pdQlOpen(x,pdQlRows()).length}catch{return ''}
 return '<small class="pd-ql-left'+(n?'':' done')+'">'+esc(n?pdT('還差 '+n,n+' left'):pdT('記完了','Done'))+'</small>'}
/* C200-090: the time row and the pet chips fill the row in equal widths (owner checklist: no empty space on the right). */
/* C200-055..058: a time row (剛剛／30 分前／1 小時前／2 小時前) lets a late entry keep roughly the right time.
   It resets every time 記一筆 opens (switching pet inside the sheet keeps it); a retried cloud save still replays its first time exactly. */
const PD_QL_AGO=[[0,'剛剛','Just now'],[30,'30 分前','30 min ago'],[60,'1 小時前','1 hr ago'],[120,'2 小時前','2 hr ago']];let pdQlAgo=0,pdQlKeepAgo=false;
function pdQlAgoHtml(){if(!pdQlAt&&!PD_QL_AGO.some(([m])=>m===pdQlAgo))pdQlAgo=0;const cus=!!pdQlAt,open=cus||pdQlAtOpen;
 return '<div class="pd-ql-ago" role="group" aria-label="'+esc(pdT('發生時間','When'))+'"><button type="button" class="mini-button pd-ql-clk'+(cus?' on':'')+'" data-pd-act="qlAt" aria-expanded="'+open+'" aria-label="'+esc(pdT('選其他時間','Pick another time'))+'">🕒</button>'+PD_QL_AGO.map(([m,z,e])=>{const on=!cus&&m===pdQlAgo;return '<button type="button" class="mini-button pd-ql-t'+(on?' on':'')+'" data-pd-act="qlAgo" data-pd-id="'+m+'" aria-pressed="'+on+'">'+esc(pdT(z,e))+'</button>'}).join('')+
  (open?'<label class="pd-ql-at"><span>'+esc(pdT('其他時間（晚於現在算昨天）','Another time (later than now = yesterday)'))+'</span><input type="time" data-pd-ql-at data-r29-now="" value="'+esc(pdQlAt)+'"></label>':'')+'</div>'}
/* C200-123: the 🕒 in 快記's time row opens a time field for anything earlier than the four quick choices (e.g. 07:00 this
   morning). A time later than now means yesterday. The time is fixed when saving, not converted to "minutes ago" on pick. */
let pdQlAt='',pdQlAtOpen=false;
document.addEventListener('change',e=>{const f=e.target;if(!f?.matches?.('.modal [data-pd-ql-at]'))return;pdQlAt=/^\d\d:\d\d$/.test(f.value)?f.value:'';pdQlAtOpen=true;
 document.querySelectorAll('.modal .pd-ql-t').forEach(b=>{const on=!pdQlAt&&Number(b.dataset.pdId)===pdQlAgo;b.classList.toggle('on',on);b.setAttribute('aria-pressed',String(on))});document.querySelector('.modal .pd-ql-clk')?.classList.toggle('on',!!pdQlAt);
 if(pdQlAt)pdLive(pdT('時間：','Time: ')+pdQlAtLabel())});
function pdQlAtDate(){if(!pdQlAt)return null;const [hh,mm]=pdQlAt.split(':').map(Number),d=new Date();d.setHours(hh,mm,0,0);if(d.getTime()>Date.now())d.setDate(d.getDate()-1);return d}
function pdQlAgoNow(){const d=pdQlAtDate();return d?Math.max(0,Math.round((Date.now()-d.getTime())/60000)):pdQlAgo}
function pdQlAtLabel(){const d=pdQlAtDate();if(!d)return '';const y=localDate(d)!==localDate();return pdT((y?'昨天 ':'今天 ')+pdQlAt,(y?'Yesterday ':'Today ')+(((d.getHours()+11)%12+1)+':'+String(d.getMinutes()).padStart(2,'0')+(d.getHours()<12?' AM':' PM')))}
/* C200-059..062: 「✓ 其餘都照常」 logs the usual choice for every quick-log row not yet logged in this sheet, one row at a time.
   Each row gets its own Undo; if one save fails, the earlier ones stay saved and the toast says which were not logged. */
/* C200-113..114: 「其餘都照常」 only skipped items logged in this sheet, so an item already logged earlier today (another visit, another
   family member) got a second 「正常」 on top of it. Anything with a known entry today now counts as done; the header says how many
   of today's items are logged (「今天已記 1／4」). */
function pdQlToday(pet,r){try{return observationRows(r.kind,pet).some(o=>o.occurred_on===localDate()&&observationKnown(o)&&(r.kind!=='appetite'||o.food_type===r.food))}catch{return false}}
function pdQlOpen(pet,rows){return rows.filter(r=>{const d=pdQlDone[pet.id+':'+r.key];return !(d&&d.day===localDate()&&observationRows(d.kind,pet).some(o=>o.id===d.id&&o.occurred_on===localDate()))&&!pdQlToday(pet,r)})}
function pdQlProgress(pet,rows){const n=rows.length-pdQlOpen(pet,rows).length;return '<small class="pd-ql-prog" data-pd-ql-prog>'+esc(n===rows.length?pdT('今天都記了 ✅','All logged today ✅'):pdT('今天已記 '+n+'／'+rows.length,'Logged today: '+n+' of '+rows.length))+'</small>'}
/* C200-141: when this pet is all logged and another living pet still has rows open, the header offers 「換假犬小黃（還差 4）」. */
function pdQlNextBtn(pet,rows){if(pdQlOpen(pet,rows).length)return '';const ps=(meta.state.pets||[]).filter(x=>!isMemorialPet(x)&&x.id!==pet.id);
 let nx=null,n=0;for(const x of ps){try{n=pdQlOpen(x,rows).length}catch{n=0}if(n){nx=x;break}}if(!nx)return '';
 return '<button type="button" class="mini-button pd-ql-next" data-pd-act="qlPet" data-pd-id="'+esc(nx.id)+'">'+esc(pdT('換'+nx.name+'（還差 '+n+'）','Next: '+nx.name+' ('+n+' left)'))+'</button>'}
function pdQlAllBtn(pet,rows){if(!pdQlOpen(pet,rows).length)return pdQlNextBtn(pet,rows);return pdQlOpen(pet,rows).length>=2?'<button type="button" class="mini-button pd-ql-all" data-pd-act="qlAll">'+esc(pdT('✓ 其餘都照常','✓ Rest as usual'))+'</button>':''}
async function pdQlAll(){const pet=currentPet();if(!pet)return;const open=pdQlOpen(pet,pdQlRows()),ok=[];if(!open.length)return;
 const all=document.querySelector('.modal .pd-ql-all');if(all)all.disabled=true;
 try{for(const r of open){try{ok.push(await pdQlSave(r.key+':'+r.ch[0][0],true))}catch(e){render();pdQlRefresh();const left=open.slice(ok.length).map(x=>pdT(x.zh,x.en)).join(pdT('、',', '));
  throw Error((ok.length?pdT('已記 '+ok.length+' 項；','Logged '+ok.length+'; '):'')+pdT('沒記到：'+left+'。','Not logged: '+left+'. ')+String(e?.message||e))}}}
 finally{if(all?.isConnected)all.disabled=false}
 const who=(meta.state.pets||[]).length>=2?pet.name:'';render();pdQlRefresh();
 toast(pdT('已記'+(who?'給 '+who:'')+' '+ok.length+' 項照常：'+open.map(r=>r.zh).join('、'),'Logged '+ok.length+' as usual'+(who?' for '+who:'')+': '+open.map(r=>r.en).join(', ')),'success')}
function pdQlAgoLabel(m){if(pdQlAt&&m===pdQlAgoNow())return pdQlAtLabel();const x=PD_QL_AGO.find(([k])=>k===m);return x?pdT(x[1],x[2]):''}
function pdQlRefresh(){const m=document.querySelector('.modal [data-pd-ql]');if(!m)return;const h=pdQlHtml();if(!h){m.remove();return}const t=document.createElement('div');t.innerHTML=h;m.replaceWith(t.firstElementChild)}
async function pdQlSave(id,quiet){const [key,status]=String(id).split(':'),r=pdQlRows().find(x=>x.key===key),pet=currentPet(),box=document.querySelector('.modal [data-pd-ql]');
 if(!r||!r.ch.some(([k])=>k===status))throw Error(pdT('快記項目不正確','Unknown quick log item'));
 if(!pet||!box||box.dataset.pdQlPet!==pet.id)throw Error(pdT('毛孩已切換，這筆沒有記；請重新打開「記一筆」','The pet changed, so nothing was logged. Open “Log something” again.'));
 if(isMemorialPet(pet))throw Error(pdT('紀念模式不記新的日常觀察','Memorial pets don’t take new daily entries'));
 /* C200-043: an unconfirmed cloud save keeps its ID and values; the next tap replays them exactly (no duplicate row).
    A different status first reloads and checks whether the earlier tap landed. */
 const pk=pet.id+':'+key,landed=id=>observationRows(r.kind,pet).find(o=>o.id===id);let pend=pdQlPend[pk];if(pend&&(pend.mode!==meta.mode||pend.owner!==(meta.user?.id||null))){delete pdQlPend[pk];pend=null}
 if(pend&&pend.status!==status){if(meta.mode==='cloud'){try{await loadCloud()}catch{}}
  const row=landed(pend.id);if(row){pdQlMark(pk,pend,row);pdQlRefresh();throw Error(pdT('剛才那筆「'+pdQlLabel(r,pend.status)+'」已經存好了；要改請先按復原','Your earlier “'+pdQlLabel(r,pend.status)+'” was saved. Undo it first to change it'))}
  delete pdQlPend[pk];pend=null}
 const d=pend?new Date(pend.v.occurred_at):(pdQlAtDate()||new Date(Date.now()-pdQlAgo*60000)),ago=pend?Math.round((Date.now()-d.getTime())/60000):pdQlAgoNow(),c={mode:meta.mode,owner:meta.user?.id||null,petId:pet.id,id:pend?pend.id:uuid(),original:null,kind:r.kind};
 const v=pend?pend.v:validateObservation({kind:r.kind,...observationFromChoice(r.kind,status),occurred_at:d.toISOString(),occurred_on:localDate(d),utc_offset_minutes:-d.getTimezoneOffset(),amount:null,unit:null,event_count:OBSERVATIONS[r.kind].count&&status==='none'?0:null,food_type:r.kind==='appetite'?r.food:'',revision:1});
 box.querySelectorAll('[data-pd-act=ql]').forEach(b=>b.disabled=true);
 try{const row=await writeObservation(c,v,'insert');c.original={...row};delete pdQlPend[pk]}
 catch(e){pdQlPend[pk]={id:c.id,v,status,mode:c.mode,owner:c.owner};
  if(c.mode==='cloud'){try{await loadCloud()}catch{}const row=landed(c.id);if(row){delete pdQlPend[pk];c.original={...row}}else throw pdQlRetryErr(e)}else throw pdQlRetryErr(e)}
 finally{box.querySelectorAll('[data-pd-act=ql]').forEach(b=>b.disabled=false)}
 pdQlMark(pk,{...c,status},c.original,localDate());/* the tap's day, so a "2 hr ago" entry just after midnight keeps its Undo */
 if(c.mode==='cloud'){try{await loadCloud()}catch{}}
 const label=pdT(r.zh,r.en)+' '+(r.ch.find(([k])=>k===status)?.[pdIsEn()?2:1]||'')+(ago>=15?pdT('（'+(pdQlAgoLabel(ago)||ago+' 分前')+'）',' ('+(pdQlAgoLabel(ago)||ago+' min ago')+')'):'');
 if(quiet)return label;const who=(meta.state.pets||[]).length>=2?pet.name:'';render();pdQlRefresh();toast(pdT('已記'+(who?'給 '+who:'')+'：'+label,'Logged'+(who?' for '+who:'')+': '+label),'success')}
async function pdQlUndo(key){const pet=currentPet(),d=pet&&pdQlDone[pet.id+':'+key];if(!d)throw Error(pdT('找不到要復原的快記','Nothing to undo'));
 if(!observationContextAlive(d))throw Error(pdT('帳號或毛孩已切換','The account or pet changed'));
 if(observationRows().some(o=>o.id===d.id))await writeObservation(d,{},'delete');delete pdQlDone[pet.id+':'+key];if(meta.observationUndo?.id===d.id)meta.observationUndo=null;
 if(d.mode==='cloud'){try{await loadCloud()}catch{}}
 render();pdQlRefresh();toast(pdT('已復原這筆快記','Quick log undone'))}
{const base=pdFabSheet;pdFabSheet=function(...a){if(!pdQlKeepAgo){pdQlAgo=0;pdQlAt='';pdQlAtOpen=false}pdQlKeepAgo=false;const r=base.apply(this,a),l=document.querySelector('.modal .pd-fab-list');if(l&&!document.querySelector('.modal [data-pd-ql]')){const h=pdQlHtml();if(h)l.insertAdjacentHTML('beforebegin',h)}return r}}
{const base=pdAct;pdAct=async function(a,id){if(a==='qlPet'){if(id===currentPet()?.id)return;const p=(meta.state.pets||[]).find(x=>x.id===id);if(!p||isMemorialPet(p))return;changePet(id);if(currentPet()?.id!==id)return;pdQlKeepAgo=true;pdFabSheet();document.querySelector('.modal [data-pd-act=qlPet][aria-pressed=true]')?.focus({preventScroll:true});pdLive(pdT('現在記給 '+p.name,'Now logging for '+p.name));return}if(a==='qlAt'){pdQlAtOpen=!pdQlAtOpen||!!pdQlAt;pdQlRefresh();const f=document.querySelector('.modal [data-pd-ql-at]');if(f)f.focus({preventScroll:true});else document.querySelector('.modal .pd-ql-clk')?.focus({preventScroll:true});return}
 if(a==='qlAgo'){const m=Number(id);if(!PD_QL_AGO.some(([k])=>k===m))return;pdQlAgo=m;if(pdQlAt){pdQlAt='';pdQlAtOpen=false;pdQlRefresh();document.querySelector('.modal .pd-ql-t[data-pd-id="'+m+'"]')?.focus({preventScroll:true})}document.querySelectorAll('.modal .pd-ql-t').forEach(b=>{const on=Number(b.dataset.pdId)===m;b.classList.toggle('on',on);b.setAttribute('aria-pressed',String(on))});pdLive(pdT('時間：','Time: ')+pdQlAgoLabel(m));return}if(a==='ql')return pdQlSave(id);if(a==='qlAll')return pdQlAll();if(a==='qlUndo')return pdQlUndo(id);return base.call(this,a,id)}}
(()=>{const st=document.createElement('style');st.dataset.pdQl='';/* --success-ink is dark ink meant for --success-bg; done text placed straight on a dark card uses the theme's light accent */st.textContent=':root{--pd-done-ink:var(--success-ink,var(--green))}:root[data-theme=dark]{--pd-done-ink:var(--green)}'+'.pd-ql{margin:0 0 14px;padding:12px;border-radius:16px;background:var(--green2)}.pd-ql-h{display:flex;flex-wrap:wrap;align-items:baseline;gap:2px 8px;margin-bottom:6px}.pd-ql-h small{font-size:12px;color:var(--muted)}.pd-ql-all,.pd-ql-next{margin-left:auto}.pd-ql-h .pd-ql-next{order:2;max-width:100%;white-space:normal;text-align:center}.pd-ql-h small.pd-ql-prog{flex-basis:100%;order:3;font-weight:700;color:var(--ink)}.pd-ql-h .pd-ql-all{order:2}.pd-ql-ago{display:grid;grid-template-columns:44px repeat(4,minmax(0,1fr));align-items:stretch;gap:6px;margin:0 0 6px}.pd-ql-ago>span{align-self:center}.pd-ql-ago .pd-ql-clk{min-height:44px;min-width:44px;padding:0;font-size:1.1em}.pd-ql-ago .pd-ql-clk.on{border-width:2px;border-color:currentColor}.pd-ql-at{grid-column:1/-1;display:flex;flex-wrap:wrap;align-items:center;gap:4px 8px;font-size:.9em}.pd-ql-at input{min-height:44px;font-size:16px;flex:1 1 8em}.pd-ql-t{padding-inline:2px;min-width:0;white-space:normal;line-height:1.15}.pd-ql-t.on{border-width:2px;border-color:currentColor;font-weight:800}.pd-ql-t.on::before{content:"✓ "}'+
 '.pd-ql-row{display:grid;grid-template-columns:minmax(0,5.5em) minmax(0,1fr);gap:6px 8px;align-items:center;padding:6px 0;border-top:1px solid color-mix(in srgb,var(--muted) 25%,transparent)}.pd-ql-row:first-of-type{border-top:0}'+
 ':root:root .pd-ql-k small.pd-ql-streak{color:var(--warn-ink,#8a4b14);font-weight:700;white-space:nowrap}[data-theme=dark] .pd-ql-k small.pd-ql-streak{color:var(--warn-ink,#f0c48a)}'+':root:root .pd-ql-k .pd-ql-undo-past{align-self:flex-start;min-height:44px;margin:8px 0 0!important;padding:0 14px}'+'.pd-ql-7{display:inline-flex;gap:3px;margin-top:4px}.pd-ql-d{width:7px;height:7px;border-radius:50%;border:1.5px solid var(--muted);box-sizing:border-box}.pd-ql-d.ok{background:var(--pd-done-ink);border-color:var(--pd-done-ink)}.pd-ql-d.alt{background:#d98b1f;border-color:#d98b1f}'+'.pd-ql-k{display:flex;flex-direction:column;font-weight:700;font-size:14px;line-height:1.3;overflow-wrap:anywhere}.pd-ql-k b{font-weight:700}.pd-ql-k small{font-weight:500;font-size:11px;color:var(--muted)}'+
 '.pd-ql-pets{display:grid;grid-template-columns:repeat(auto-fit,minmax(6.5em,1fr));gap:6px;margin:2px 0 6px}.pd-ql-pet{min-height:44px;padding:0 8px;min-width:0;overflow-wrap:anywhere}.pd-ql-pet.on{border-width:2px;border-color:currentColor;font-weight:800}.pd-ql-pet.on::before{content:"✓ "}.pd-ql-pet small.pd-ql-left{display:block;font-size:.78em;font-weight:600;line-height:1.1}.pd-ql-pet small.pd-ql-left.done{color:var(--pd-done-ink)}:root[data-theme=dark] .pd-ql-pet small.pd-ql-left.done{color:var(--ink)}.pd-ql-ch{display:flex;flex-wrap:wrap;gap:6px}.pd-ql-ch .mini-button{min-height:44px;min-width:44px;padding:0 10px;flex:1 1 auto}'+
 /* C200-102: choices sit in equal columns (one row in Chinese); English four-choice rows go 2×2 instead of leaving one long button alone on a second line. */
 '.pd-ql-ch{display:grid;grid-template-columns:repeat(var(--pd-n,3),minmax(0,1fr));align-items:stretch}.pd-ql-ch[data-n="2"]{--pd-n:2}.pd-ql-ch[data-n="4"]{--pd-n:4}html[lang=en] .pd-ql-ch[data-n="4"]{--pd-n:2}.pd-ql-ch .mini-button{padding:0 4px;white-space:normal;line-height:1.15;overflow-wrap:normal}'+
 /* C200-106: observation history rows put three buttons (edit, save as template, log again) beside the text; the text got 87px in
    Chinese and 0px in English (one letter per line). The buttons now sit on their own line under the text, at every width. */
 ':root:root .observation-history .entry{flex-wrap:wrap;row-gap:6px}:root:root .observation-history .entry>.entry-text{flex:1 1 0;min-width:min(60%,12em)}:root:root .observation-history .entry>.entry-end{flex:1 0 100%;width:auto;display:flex;flex-direction:row;flex-wrap:wrap;justify-content:flex-end;align-items:center;gap:8px;white-space:normal}'+
 '@media (max-width:379px){html[lang=en] .pd-ql-row{grid-template-columns:minmax(0,1fr)}html[lang=en] .pd-ql-k{flex-direction:row;flex-wrap:wrap;align-items:baseline;gap:0 8px}}@media (max-width:339px){.pd-ql-row{grid-template-columns:minmax(0,1fr)}.pd-ql-k{flex-direction:row;flex-wrap:wrap;align-items:baseline;gap:0 8px}}';document.head.append(st)})();
/* C200-031..034 (11/30, Boss approved C 多寵與記錄者): with two or more pets, every sheet that writes for one pet says which pet
   at the top (「記給：🐶 阿福」), so nobody logs for the wrong one. Only sheets that don't already name the pet get the line;
   it is text, not colour. One pet: nothing changes. The quick log toast names the pet too (in pdQlSave). */
const PD_FOR_FORMS=['diary','diaryEdit','fund','fundEdit','health','healthEdit','medication','medicationEdit','routine','routineDone','observation','observationBatch','customRecord','customDay','activityManual','activityEdit','quickWeight','doseDetail'];
function pdForPetNeeded(sheet){if(!sheet||sheet.querySelector('[data-pd-for-pet]'))return false;
 return PD_FOR_FORMS.some(f=>sheet.querySelector('form[data-form="'+f+'"]'))||!!sheet.querySelector('[data-pd-act=abnPick],[data-action=groomingDiary],[data-pd-act=obsGroup]')}
function pdForPetMark(){try{if((meta.state?.pets||[]).length<2)return;const sheet=document.querySelector('.modal'),pet=currentPet();if(!pet||!pdForPetNeeded(sheet))return;
 const body=[...sheet.children].filter(n=>!n.classList.contains('modal-top')).map(n=>n.innerText||n.textContent||'').join(' ');if(body.includes(pet.name))return;
 const top=sheet.querySelector('.modal-top');if(!top)return;const n=document.createElement('p');n.className='pd-for-pet';n.dataset.pdForPet=pet.id;
 n.innerHTML='<span class="pd-for-pet-k">'+esc(pdT('記給','For'))+'</span><span class="pd-for-pet-face" aria-hidden="true">'+(typeof petEmoji==='function'?petEmoji(pet):'🐾')+'</span><strong>'+esc(pet.name)+'</strong>'+(isMemorialPet(pet)?'<small>'+esc(pdT('紀念模式','Memorial'))+'</small>':'');
 top.after(n)}catch{}}
{const base=modal;modal=function(...a){const r=base.apply(this,a);pdForPetMark();return r}}
(()=>{const st=document.createElement('style');st.dataset.pdForPet='';st.textContent='.pd-for-pet{display:flex;align-items:center;flex-wrap:wrap;gap:6px;margin:0 0 12px;padding:8px 12px;border-radius:12px;background:var(--green2);font-size:15px;line-height:1.35}'+
 '.pd-for-pet-k{font-size:13px;color:var(--muted);font-weight:600}.pd-for-pet strong{overflow-wrap:anywhere}.pd-for-pet small{font-size:12px;color:var(--muted)}';document.head.append(st)})();
/* C200-035..038 (11/30, Boss approved E 例行照護文案): overdue care reads 「已過 2 天」 alone (no extra 「· 已到時間」);
   English gets 「2 days overdue」/「in 3 days」/「Skipped」 instead of Chinese. Dates and schedules are untouched. */
{const base=routineDueText;routineDueText=function(...a){const t=base.apply(this,a);let m;
 if((m=/^已過 (\d+) 天$/.exec(t)))return pdT(t,m[1]+' day'+(m[1]==='1'?'':'s')+' overdue');
 if((m=/^還有 (\d+) 天$/.exec(t)))return pdT(t,'in '+m[1]+' days');
 return ({'今天':pdT(t,'today'),'明天':pdT(t,'tomorrow'),'已暫停':pdT(t,'paused'),'已完成':pdT(t,'done')})[t]||t}}
{const base=todayTaskEntry;todayTaskEntry=function(t,...a){let html=base.call(this,t,...a);if(!t?.id?.startsWith('routine:'))return html;
 const over=/(已過 \d+ 天|\d+ days? overdue)/;
 if(t.state==='overdue'&&over.test(html))html=html.replace(/ · (已到時間|due now)(<\/small>)/,'$2');
 if(t.state==='overdue')html=html.replace(/ · 已到時間(<\/small>)/,esc(pdT(' · 已到時間',' · due now'))+'$1');
 if(t.state==='skipped')html=html.replace(/ · 已略過(<\/small>)/,esc(pdT(' · 已略過',' · skipped'))+'$1');
 return html}}
/* C200-039..042 (11/30, Boss approved D 看診包／交接卡): both texts say when they were made, so an old copy reads as old;
   the handoff card adds 【今天】 — each of today's medicine slots and due care as 已記吃藥／已記略過／還沒記錄 (records only,
   never "given" or "missed"). Nothing is inferred; the owner can still edit the text before sharing. */
function pdMadeLine(){const d=new Date(),hm=String(d.getHours()).padStart(2,'0')+':'+String(d.getMinutes()).padStart(2,'0');
 return pdT('製作：'+b11Md(localDate(d))+' '+hm+'（之後的變化不會更新到這份文字）','Made: '+localDate(d)+' '+hm+' (later changes won’t appear in this text)')}
function pdAddMade(text){const t=String(text);if(/^(製作|Made)：|^Made: /m.test(t))return t;const lines=t.split('\n'),j=lines.findIndex((l,k)=>k>0&&l.trim()==='');
 if(j<0)return t+'\n'+pdMadeLine();lines.splice(j,0,pdMadeLine());return lines.join('\n')}
/* C200-065..067: 【今天】 also lists today's daily observations (time, item, status, oldest first, at most 8),
   so a sitter sees e.g. "19:00 便便：偏軟" without opening the app. Only what was recorded; nothing is judged. */
function pdHm12(hm){if(!pdIsEn())return hm;const [H,M]=hm.split(':').map(Number);return ((H%12)||12)+':'+String(M).padStart(2,'0')+(H<12?' AM':' PM')}/* English times read 8:00 AM, like the rest of the English card */
/* C200-142: then 「還沒記：乾糧、尿尿」 — the quick-log items with nothing today, so the carer knows what is still open (a record list, not a judgement). */
function pdObsOpenLine(pet){let o=[];try{o=pdQlOpen(pet,pdQlRows())}catch{return ''}return o.length?'• '+pdT('還沒記：','Not logged yet: ')+o.map(r=>pdT(r.zh,r.en)).join(pdT('、',', ')):''}
function pdObsHandoff(){const pet=currentPet();let rows=[];try{rows=observationRows('',pet,localDate()).filter(observationKnown)}catch{return []}
 if(!rows.length){const ol=pdObsOpenLine(pet);return ol?[pdT('今天的觀察：','Observations today:'),ol]:[]}const en=pdIsEn(),tr=x=>en&&typeof dataLabel==='function'?dataLabel(x):x,tl=x=>en&&typeof PawDaysEnglishNative==='object'?PawDaysEnglishNative.translate(x):x;/* tl: the app's own observation names; tr: what the owner typed */
 const line=o=>{const d=new Date(o.occurred_at),hm=String(d.getHours()).padStart(2,'0')+':'+String(d.getMinutes()).padStart(2,'0'),O=OBSERVATIONS[o.kind]||{};
  const q=PD_QL.find(r=>r.kind===o.kind&&(o.kind!=='appetite'||r.food===o.food_type)),name=q?pdT(q.zh,q.en):tl(O.label||o.kind)+(o.food_type?pdT('（'+o.food_type+'）',' ('+tr(o.food_type)+')'):'');
  const st=q?.ch.find(([k])=>k===o.status),stl=st?pdT(st[1],st[2]):tl((O.choices||[]).find(([k])=>k===o.status)?.[1]||o.status);
  return '• '+pdHm12(hm)+' '+name+pdT('：',': ')+stl+(Number(o.event_count)>1?pdT(' '+o.event_count+' 次',' ×'+o.event_count):'')};
 const list=rows.slice().reverse(),more=list.length-8;
 return [pdT('今天的觀察：','Observations today:'),...list.slice(0,8).map(line),...(more>0?[pdT('（還有 '+more+' 筆，見 App）','('+more+' more in the app)')]:[]),pdObsOpenLine(pet)].filter(Boolean)}
function pdTodayHandoff(){let ts=[];try{ts=todayTasks()}catch{return []}
 const st=t=>t.state==='done'?(t.id.startsWith('med:')?pdT('已記吃藥','logged as given'):pdT('已完成','done')):t.state==='skipped'?pdT('已記略過','logged as skipped'):pdT('還沒記錄','not logged yet');
 const rows=ts.filter(t=>t.id.startsWith('med:')||t.id.startsWith('routine:')).sort((a,b)=>String(a.sort).localeCompare(String(b.sort)));
 const head=pdT('【今天 '+b11Md(localDate())+'】','【Today '+localDate()+'】');
 const obs=pdObsHandoff();
 if(!rows.length)return [head,pdT('今天沒有排定的用藥或照護。','No medicine or care scheduled today.'),...obs,''];
 return [head,...rows.map(t=>'• '+(t.slot&&/^\d\d:\d\d$/.test(t.slot)?pdHm12(t.slot)+' ':'')+t.label+pdT('：',': ')+st(t)),...obs,pdT('（依 App 紀錄；請照顧者記下實際時間）','(From the app’s records; ask the carer to note the actual times.)'),'']}
{const base=tidyHandoffText;tidyHandoffText=function(...a){let t=pdAddMade(base.apply(this,a));if(/^【(今天|Today) /m.test(t))return t;
 const add=pdTodayHandoff().join('\n'),k=t.search(/^【(獸醫診所|Vet clinic)/m);return k<0?t+'\n\n'+add:t.slice(0,k)+add+'\n'+t.slice(k)}}
/* vet pack: same fact on the existing 毛孩 line, so the pack stays as short as before */
{const base=tidyVetText;tidyVetText=function(...a){const t=String(base.apply(this,a));if(/｜製作 \d/.test(t))return t;const d=new Date();
 return t.replace(/^(毛孩：.*)$/m,'$1｜製作 '+b11Md(localDate(d))+' '+String(d.getHours()).padStart(2,'0')+':'+String(d.getMinutes()).padStart(2,'0'))}}
/* English skips tidyApply, so add the same lines to the raw text before the line-by-line translation runs. */
/* C200-068: English also gets the emergency-info lines the Chinese tidy adds (chip number, clinic phone, backup contact);
   before, the English sitter card and vet pack left them out. */
{const base=shareTextModal;shareTextModal=function(title,text,...r){try{if(currentLocale()==='en'&&(title==='照護交接卡'||title==='看診準備包')){
 if(title==='照護交接卡')text=tidyHandoffText(text);else{const secs=tidySections(text);tidyChip(secs);text=tidyJoin(secs)}}}catch{}
 const out=base.call(this,title,text,...r);try{if(pdIsEn()&&(title==='照護交接卡'||title==='看診準備包'))pdGlanceEn(title==='看診準備包'?'vet':'care')}catch{}return out}}
/* C200-105: the four "at a glance" tiles (medications, clinic phone, contact, allergies / last visit, weight) were Chinese-only;
   the English sitter card and vet pack get the same tiles in English, above "Choose what to share". */
function pdGlanceEn(kind){const sheet=document.querySelector('.modal'),p=currentPet();if(!sheet||!p||sheet.querySelector('[data-glance]'))return;
 const meds=owned('medications').filter(m=>m.active),ws=owned('health_records').filter(h=>Number(h.weight_kg)>0).sort((a,b)=>String(a.occurred_on).localeCompare(String(b.occurred_on))),
  lastVisit=owned('health_records').filter(h=>h.kind==='visit').map(h=>h.occurred_on).sort().at(-1),e=p.profile_details?.emergency||{},
  nw=v=>esc(v).replace(/(\+?\d[\d\- ]{5,}\d)/g,'<span class="glance-nw">$1</span>'),
  cell=(ic,l,v)=>'<div class="glance-cell"><span>'+ic+' '+esc(l)+'</span><strong>'+nw(v)+'</strong></div>',none='Not filled in',
  ago=d=>{const n=Math.round((new Date(localDate()+'T00:00:00Z')-new Date(d+'T00:00:00Z'))/864e5);return n<=0?'today':n===1?'yesterday':n+' days ago'};
 const cells=kind==='vet'?[cell('🩺','Last vet visit',lastVisit?pdMdL(lastVisit)+' · '+ago(lastVisit):'No record'),cell('💊','Medications in use',String(meds.length)),cell('⚖️','Latest weight',ws.length?Number(ws.at(-1).weight_kg)+' kg':'No record'),cell('⚠️','Allergies',p.allergies?'Yes, see below':none)]
  :[cell('💊','Medications in use',String(meds.length)),cell('🏥','Clinic phone',e.clinic_phone||latestClinic(p)?.clinic_phone||none),cell('📞','Emergency contact',e.contact_name||e.contact_phone?[e.contact_name,e.contact_phone].filter(Boolean).join(' '):none),cell('⚠️','Allergies',p.allergies?'Yes, see below':none)];
 const at=sheet.querySelector('.share-options')||sheet.querySelector('#care-handoff-text');at?.insertAdjacentHTML('beforebegin','<div class="glance" data-glance="'+kind+'" aria-label="At a glance">'+cells.join('')+'</div>')}
/* C200-079..080: the English sitter card now carries the chip line (batch 13), so the share option must work in English too:
   unticking 「包含晶片號碼」 removes "Microchip number: …" (the base filter only knew the Chinese prefix), and the option reads in English. */
{const base=applyShareSelection;applyShareSelection=function(sheet,...a){const r=base.call(this,sheet,...a);try{if(!shareSelection(sheet).includes('chip')){const box=sheet.querySelector('#care-handoff-text'),t=box.value.split('\n').filter(l=>!/^Microchip number[：:]/.test(l)).join('\n');if(t!==box.value){box.value=t;sheet._share.generated=t;fitSharePreview(sheet)}}}catch{}return r}}
/* In English the preview is translated line by line after the share sections were built from the Chinese text, so the sections,
   the saved copy and the lifted closing line stayed Chinese: every tick showed 「預覽有手動修改」 and regenerating put Chinese back.
   Once the translation lands, map it back line by line (only when every line lines up; otherwise nothing changes). */
/* C200-088: words the line translator leaves in Chinese in these cards (the sitter card's medication line ends in 「（長期）」). */
/* C200-112: the sitter card said "Every day 8:00 AM" while the vet pack and health page say "Every day at 8:00 AM". */
const PD_SHARE_EN_FIX=[[/[（(]長期[）)]/g,'(ongoing)'],[/\bEvery day (\d{1,2}:\d\d [AP]M)/g,'Every day at $1']];
function pdShareEnSync(sheet){const st=sheet?._share,box=sheet?.querySelector('#care-handoff-text');if(!st||st.pdEn||!box||!pdIsEn()||box.value===st.generated)return;
 {let v=box.value;for(const [re,to] of PD_SHARE_EN_FIX)v=v.replace(re,to);if(meta.modal==='看診準備包')v=pdVetEnTidy(v);else if(meta.modal==='照護交接卡')v=pdEnNoYear(v);if(v!==box.value)box.value=v}
 const G=st.generated.split('\n'),V=box.value.split('\n');if(G.length!==V.length)return;let k=0;
 const parts=st.parts.map(p=>({...p,lines:p.lines.map(l=>{if(k>=0&&G[k]===l)return V[k++];k=-1;return l})}));if(k<0)return;
 const rest=G.slice(k);if(rest.some(l=>l.trim()&&l!==sheet._c07))return;
 if(sheet._c07&&G.at(-1)===sheet._c07)sheet._c07=V.at(-1);st.parts=parts;st.generated=box.value;st.pdEn=true}
/* C200-086..087: the English vet pack skips the Chinese tidy, so it had no microchip line and no "made" time. Add both to the
   text before the sections are built and the line translator runs (text node and value together, so the translation still lands). */
/* C200-117..119: the English vet pack gets the same tidy as the Chinese one: an empty activity section is one line (and a
   filled one loses the date-range and "counted by" lines), this year's dates lose ", 2026", and the clinic shared by every
   health row is named once in the section title instead of on each row. Line counts stay the same after translation. */
function pdVetEnAct(secs){const s=secs.find(x=>x.head==='【活動統計】');if(!s)return;
 if(s.body.some(l=>l.includes('這段期間尚無活動紀錄')))tidySet(s,['未記錄（沒有紀錄不代表沒有活動）']);else s.body=s.body.filter(l=>!/^\d{4}-\d\d-\d\d ～ /.test(l)&&!l.startsWith('依活動開始'))}
/* C200-120: the English sitter card drops this year too ("Made: Nov 30, 7:00 PM", "— Today, Nov 30 —"). */
function pdEnNoYear(v){const y=String(new Date().getFullYear());
 return v.replace(/^— Today (?=[A-Z][a-z]{2} \d)/m,'— Today, ').replace(new RegExp('\\b((?:'+PD_EN_MON.join('|')+') \\d{1,2}), '+y+'(?= \\d)','g'),'$1,').replace(new RegExp('\\b((?:'+PD_EN_MON.join('|')+') \\d{1,2}), '+y+'\\b','g'),'$1')}
function pdVetEnTidy(v){v=pdEnNoYear(v);
 const L=v.split('\n'),h=L.findIndex(l=>/^— Recent health records/.test(l));if(h<0)return v;let e=h+1;while(e<L.length&&L[e].startsWith('• '))e++;
 const rows=L.slice(h+1,e),last=rows.map(l=>{const m=l.match(/ \| ([^|]+)$/);return m?m[1]:''}),cnt=new Map();last.forEach(x=>x&&cnt.set(x,(cnt.get(x)||0)+1));
 const main=[...cnt].sort((a,b)=>b[1]-a[1])[0];if(!main||main[1]<2||/\d/.test(main[0]))return v;
 rows.forEach((l,i)=>{if(last[i]===main[0])L[h+1+i]=l.slice(0,-(' | '+main[0]).length)});L[h]=L[h].replace(/ —$/,' · '+main[0]+' —');return L.join('\n')}
function pdVetEnPrep(sheet){const box=sheet?.querySelector('#care-handoff-text');if(!box||!pdIsEn()||meta.modal!=='看診準備包'||!currentPet())return;
 let t=box.value;if(/^【看診準備包】/.test(t)===false||/^(製作|Made)[：:]/m.test(t))return;const secs=tidySections(t);tidyChip(secs);pdVetEnAct(secs);t=pdAddMade(tidyJoin(secs));
 if(t!==box.value){box.textContent=t;box.value=t}}
{const base=enhanceShareSheet;enhanceShareSheet=function(sheet,...a){try{pdVetEnPrep(sheet)}catch{}const r=base.call(this,sheet,...a);try{if(pdIsEn()&&sheet?.querySelector('#care-handoff-text')&&meta.modal==='看診準備包')pdGlanceEn('vet')}catch{}try{if(pdIsEn()&&sheet){for(const ms of [0,250])setTimeout(()=>{try{pdShareEnSync(sheet)}catch{}},ms)}}catch{}try{if(pdIsEn()){const c=sheet?.querySelector('[data-share-part=chip]'),l=c?.closest('label');if(l&&/晶片/.test(l.textContent)){l.replaceChildren(c,document.createTextNode(' Include microchip number (sensitive)'))}
  if(!c&&sheet?.querySelector('#care-handoff-text')?.value.split('\n').some(l=>/^Microchip number[：:]/.test(l))){const fs=sheet.querySelector('.share-options fieldset');if(fs){const lab=document.createElement('label');lab.innerHTML='<input type="checkbox" data-share-part="chip" checked> Include microchip number (sensitive)';fs.append(lab)}}}}catch{}return r}}
/* C200-069..072: 緊急與走失 — each saved phone number gets a 「撥打」 tel: link (one tap to call the clinic or contact in an emergency),
   and each row its own icon instead of five identical 🆘. Only digits, +, # and * go into the link; the shown text is what was entered. */
const PD_EM_IC={chip:['🪪','id'],clinic:['🏥','hospital'],clinic_phone:['☎️','phone'],contact_name:['💗','heart'],contact_phone:['☎️','phone']};
function pdTel(v){const d=String(v||'').replace(/[^0-9+#*]/g,'');return d.replace(/\D/g,'').length>=3?d:''}
function pdEmergencyTidy(){const m=document.querySelector('.modal');const p=currentPet();if(!m||!p)return;const e=p.profile_details?.emergency||{};
 for(const [k,label] of EMERGENCY_FIELDS){if(!e[k])continue;const lab=uiCopy(label,typeof dataLabel==='function'?dataLabel(label):label);
  const ent=[...m.querySelectorAll('.entry')].find(x=>{const t=x.querySelector('.entry-text strong')?.textContent.trim();return t===label||t===lab});if(!ent||ent.dataset.pdEm)continue;ent.dataset.pdEm=k;
  const ic=PD_EM_IC[k],box=ent.querySelector('.entry-emoji');if(ic&&box){const sp=box.querySelector('.pd-ic');if(sp){sp.dataset.ic=ic[1];sp.textContent=ic[0]}else box.textContent=ic[0]}
  const tel=/phone$/.test(k)&&pdTel(e[k]);if(tel&&!ent.querySelector('a[href^="tel:"]'))ent.insertAdjacentHTML('beforeend','<div class="entry-end"><a class="mini-button pd-tel" href="tel:'+esc(tel)+'" aria-label="'+esc(pdT('撥打'+label+' '+e[k],'Call '+lab+' '+e[k]))+'">'+esc(pdT('撥打','Call'))+'</a></div>')}}
{const base=emergencySheet;emergencySheet=function(...a){const r=base.apply(this,a);try{pdEmergencyTidy()}catch{}return r}}
/* C200-083: English tab label 「Memories & Activity」 ran into its neighbours (320px and 390px); English tab labels wrap between words, at 10px on narrow phones. */
(()=>{const st=document.createElement('style');st.dataset.pdTabEn='';st.textContent='html[lang=en] .tabbar button small{white-space:normal;line-height:1.1;text-align:center;max-width:100%}@media (max-width:380px){html[lang=en] .tabbar button small{font-size:10px;letter-spacing:-.01em}}';document.head.append(st)})();
(()=>{const st=document.createElement('style');st.dataset.pdEm='';st.textContent='.pd-tel{display:inline-flex;align-items:center;justify-content:center;min-height:44px;min-width:44px;padding:0 14px;text-decoration:none;white-space:nowrap}';document.head.append(st)})();
/* C200-073..076: a memorial (rainbow) pet's 健康 tab no longer invites setting up new reminders: the empty 例行照護 block
   (「設定頻率，完成後自動算下次日期」), the daily-observation 「⏰ 提醒設定」 button and the empty-medication prompt
   (「可每天打卡並加入 iPhone 行事曆提醒」) are hidden or reworded. Existing records, ＋ 健康紀錄／＋ 用藥 backfill and routines that already exist stay. */
function pdMemHealth(){const s=document.getElementById('screen'),p=currentPet();if(!s||meta.tab!=='health'||!p||!isMemorialPet(p))return;
 const cr=s.querySelector('section.care-routines');if(cr&&!cr.hidden&&cr.querySelector('.empty [data-action=addRoutine]')){cr.hidden=true;cr.dataset.pdMem='hidden'}
 s.querySelectorAll('button[data-action=dailyReminder]:not([hidden])').forEach(b=>{b.hidden=true;b.dataset.pdMem='hidden'});
 const em=s.querySelector('.empty [data-action=emptyAdd][data-id=addMedication]')?.closest('.empty');if(em&&!s.querySelector('[data-pd-mem-med]')){const n=document.createElement('p');n.className='caption';n.dataset.pdMemMed='';n.textContent=pdT('沒有用藥紀錄。','No medication records.');em.replaceWith(n)}}
/* C200-089: the home 今日待辦 line 「1 項待完成 · 1 項已到時間」 read like two items when it was one; it now says
   「1 項待完成（已到時間）」, 「3 項待完成（其中 1 項已到時間）」 / "1 to do (due now)", "3 to do (1 due now)". */
function pdProgLine(){for(const c of document.querySelectorAll('#screen .today-tasks progress + p.caption')){const t=c.textContent;let m=t.match(/^(\d+) 項待完成 · (\d+) 項已到時間$/);
  if(m&&!pdIsEn()){c.textContent=m[1]+' 項待完成（'+(m[1]===m[2]?(m[1]==='1'?'':'都'):'其中 '+m[2]+' 項')+'已到時間）';continue}
  m=t.match(/^(\d+) to do · (\d+) due now$/);if(m)c.textContent=m[1]+' to do ('+(m[1]===m[2]?(m[1]==='1'?'':'all '):m[2]+' ')+'due now)'}}
/* C200-091..092: the 今日待辦 sheet subtitle used an ISO date (「假犬阿福 · 2026-11-30 · 0 項待完成」); it now reads like the rest of the
   app (「假犬阿福 · 11/30（一）· 1 項待完成」), and with nothing left says 「都完成了 ✅」 / "All done ✅". */
function pdTasksCap(){const c=document.querySelector('.modal .all-tasks')?.previousElementSibling;if(!c?.matches('p.caption')||c.dataset.pdCap)return;const t=c.textContent,day=localDate();
 let m=t.match(/^(.*) · (\d{4}-\d\d-\d\d) · (\d+) 項待完成$/);
 if(m&&!pdIsEn()&&m[2]===day){c.textContent=m[1]+' · '+b11Md(day)+'（'+WEEKDAY_LABELS[isoWeekday(day)-1]+'）· '+(m[3]==='0'?'都完成了 ✅':m[3]+' 項待完成');c.dataset.pdCap='';return}
 m=t.match(/^(.*) · (.+) · 0 to do$/);if(m){c.textContent=m[1]+' · '+m[2]+' · All done ✅';c.dataset.pdCap=''}}
/* C200-093..095: health lists showed raw ISO dates and every observation carried 「(UTC+08:00)」 even in the phone's own zone
   (English made it worse: "(UTC+8:00 AM)"). Dates now read 11/30（一） / Mon, Nov 30; the zone stays only when it differs from
   this device's zone, so a record logged abroad is still marked. Display only: stored records are not touched. */
const PD_EN_MON=['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'],PD_EN_WD=['Mon','Tue','Wed','Thu','Fri','Sat','Sun'];
function pdDay(d){if(!pdIsEn())return b11Md(d)+'（'+WEEKDAY_LABELS[isoWeekday(d)-1]+'）';const [y,m,n]=d.split('-').map(Number);return PD_EN_WD[isoWeekday(d)-1]+', '+PD_EN_MON[m-1]+' '+n+(y===Number(localDate().slice(0,4))?'':', '+y)}
function pdMdL(d){if(!pdIsEn())return b11Md(d);const [y,m,n]=d.split('-').map(Number);return PD_EN_MON[m-1]+' '+n+(y===Number(localDate().slice(0,4))?'':', '+y)}
function pdDateTidy(){const local=observationZone(-new Date().getTimezoneOffset()),en=pdIsEn();
 document.querySelectorAll('#screen .entry-text small, #screen li[data-since] small, .modal .entry-text small').forEach(n=>{if(n.children.length||n.dataset.pdDt===n.textContent)return;const t=n.textContent;let m,out=null;
  if(!en&&(m=t.match(/^(\d{4}-\d\d-\d\d) (\d\d:\d\d) \((UTC[+−]\d\d:\d\d)\)(.*)$/)))out=pdDay(m[1])+' '+m[2]+(m[3]===local?'':' ('+m[3]+')')+m[4];
  else if(en&&(m=t.match(/^([A-Z][a-z]{2}) (\d{1,2}), (\d{4}) (\d{1,2}:\d\d [AP]M) \(UTC([+−])(\d{1,2}):(\d\d)(?: ([AP]M))?\)(.*)$/))&&PD_EN_MON.includes(m[1])){
   let H=Number(m[6]);if(m[8])H=m[8]==='PM'?(H%12)+12:H%12;const zone='UTC'+m[5]+String(H).padStart(2,'0')+':'+m[7],d=m[3]+'-'+String(PD_EN_MON.indexOf(m[1])+1).padStart(2,'0')+'-'+m[2].padStart(2,'0');
   out=pdDay(d)+', '+m[4]+(zone===local?'':' ('+zone+')')+m[9]}
  else if((m=t.match(/^(\d{4}-\d\d-\d\d)( · .*|)$/)))out=pdDay(m[1])+m[2];
  else if((m=t.match(/^(最近一次|Latest) (\d{4}-\d\d-\d\d)$/)))out=m[1]+' '+pdDay(m[2]);
  if(out!=null&&!en)out=out.replace(/） /g,'）');if(out!=null&&out!==t){n.textContent=out;n.dataset.pdDt=out}})}
/* C200-099..100: the home date strip showed 2026-11-30; it now reads 2026/11/30 / Nov 30, 2026, and the English label
   "Together since" (over a day count) reads "Together". */
function pdYmd(d){const [y,m,n]=d.split('-').map(Number);return pdIsEn()?PD_EN_MON[m-1]+' '+n+', '+y:y+'/'+m+'/'+n}
function pdGridTidy(){document.querySelectorAll('#screen .pet-date-grid > div').forEach(c=>{const v=c.querySelector('strong'),k=c.querySelector('small');if(!v)return;
 if(/^\d{4}-\d\d-\d\d$/.test(v.textContent))v.textContent=pdYmd(v.textContent);if(k&&k.textContent==='Together since'&&/^[\d,]+ days?$/.test(v.textContent))k.textContent='Together'})}
/* C200-109: an anniversary with no date (birthday not filled in) still offered 「⏰ 提醒」, which only opened a sheet saying to go and
   edit the pet. The button now says 「填日期」 and opens the pet profile directly. */
function pdAnnivNoDate(){const p=currentPet();if(!p)return;document.querySelectorAll('.modal button[data-action=anniversarySettings]').forEach(b=>{const t=b.parentElement.querySelector('.entry-text small')?.textContent;
 if(t!=='尚未填寫日期'&&t!=='No date yet')return;const kind=b.dataset.id;b.dataset.action='editPet';b.dataset.id=p.id;b.dataset.pdAnnivNodate=kind;b.textContent=pdT('✎ 填日期','✎ Add date');b.setAttribute('aria-label',pdT((kind==='birthday'?'生日':'收編日')+'：填日期',(kind==='birthday'?'Birthday':'Gotcha day')+': add date'))})}
/* C200-111: period captions in Chinese sheets (本週回顧, 健康評估, 活動期間, 疫苗與回診總覽) still read 「2026-11-24 ～ 2026-11-30」 and
   「最近一次就醫：2026-11-29」; they now read 「11/24 ～ 11/30」 and 「最近一次就醫：11/29（日）」. Text nodes only, so links and
   buttons inside are untouched; English already shows month names. */
function pdRangeTidy(){if(pdIsEn())return;document.querySelectorAll('.modal :is(p.caption,caption,label)').forEach(el=>{for(const n of el.childNodes){if(n.nodeType!==3||!/\d{4}-\d\d-\d\d/.test(n.nodeValue))continue;
 const v=n.nodeValue.replace(/(\d{4}-\d\d-\d\d) ～ (\d{4}-\d\d-\d\d)/g,(_,a,b)=>b11Md(a)+' ～ '+b11Md(b)).replace(/^最近一次就醫：(\d{4}-\d\d-\d\d)$/,(_,d)=>'最近一次就醫：'+pdDay(d));if(v!==n.nodeValue)n.nodeValue=v}})}
/* C200-096: the English pet list said 「🌈 紀念模式 · Together (4292 days)」 for a pet in memory. */
function pdPetsEn(){if(!pdIsEn())return;document.querySelectorAll('.modal .pet-meta small').forEach(n=>{const m=n.textContent.match(/^🌈 (?:紀念模式|Memorial mode) · (?:Together \((\d[\d,]*) days?\)|相伴 (\d+) 天)$/);if(m){const d=Number((m[1]||m[2]).replace(/,/g,''));n.textContent='🌈 In memory · '+d.toLocaleString('en-US')+(d===1?' day':' days')+' together'}})}
{let q=false;const run=()=>{q=false;try{pdMemHealth()}catch{}try{pdPetsEn()}catch{}try{pdRangeTidy()}catch{}try{pdAnnivNoDate()}catch{}try{pdGridTidy()}catch{}try{pdProgLine()}catch{}try{pdTasksCap()}catch{}try{pdDateTidy()}catch{}};new MutationObserver(()=>{if(!q){q=true;queueMicrotask(run)}}).observe(document.body,{childList:true,subtree:true});run()}
/* C200-047..050: right after 「待吃藥」 is tapped, the item folds into 「查看已完成」. A line 「剛記：假藥一號 08:00 已吃藥 · 復原」
   stays where you tapped (home and the 今日待辦 sheet) for 10 minutes, so a wrong tap is one tap to fix. 復原 uses the same
   dose toggle as the completed button (same record, same cloud path); nothing new is written. */
function pdDoseUndoLive(){const u=meta.pdDoseUndo;if(!u)return null;
 if(u.mode!==meta.mode||u.owner!==(meta.user?.id||null)||u.petId!==currentPet()?.id||u.day!==localDate()||Date.now()-u.at>600000)return null;
 const m=(meta.state.medications||[]).find(x=>x.id===u.id);if(!m||doseLog(m,u.day,u.slot)?.status!=='taken')return null;return u}
function pdDoseUndoHtml(u){return '<p class="card-note pd-dose-undo" role="status" data-pd-dose-undo>'+esc(pdT('剛記：'+u.label+' 已吃藥','Just logged: '+u.label+' given'))+
 ' <button type="button" class="mini-button" data-pd-act="doseUndo">'+esc(pdT('復原','Undo'))+'</button></p>'}
function pdDoseUndoPaint(){const md=document.querySelector('.modal'),top=md?.scrollTop;try{pdDoseUndoPaint0(!!md)}finally{if(md&&md.isConnected&&md.scrollTop!==top)md.scrollTop=top}}
function pdDoseUndoPaint0(sheetOpen){const u=pdDoseUndoLive(),html=u?pdDoseUndoHtml(u):'',key=u?u.id+'|'+u.slot+'|'+u.at+'|'+currentLocale():'';
 const spots=[sheetOpen?null:(document.querySelector('.pd-today .pd-sec-head')||document.querySelector('.pd-today .dose-head')),(()=>{const l=document.querySelector('.modal .all-tasks'),m=l?.closest('.modal');return l&&m&&m.scrollTop<=0?l:null})() /* a scrolled long list keeps its place */].filter(Boolean);
 for(const n of document.querySelectorAll('[data-pd-dose-undo]'))if(sheetOpen&&!n.closest('.modal'))continue;else if(!u||n.dataset.pdDoseUndo!==key||!spots.some(t=>t===n.previousElementSibling||t===n.parentElement))n.remove();
 if(!u)return;for(const t of spots){const inSheet=t.matches('.all-tasks'),have=inSheet?t.firstElementChild:t.nextElementSibling;if(have?.dataset?.pdDoseUndo===key)continue;
  t.insertAdjacentHTML(inSheet?'afterbegin':'afterend',html.replace('data-pd-dose-undo','data-pd-dose-undo="'+esc(key)+'"'))}}
{const base=pdHome3;pdHome3=function(...a){const r=base.apply(this,a);try{pdDoseUndoPaint()}catch{}return r}}
{const base=handleAction;handleAction=async function(action,id,slot,...rest){
 if(action!=='dose')return base.call(this,action,id,slot,...rest);
 const m=(meta.state.medications||[]).find(x=>x.id===id),day=localDate();let sl=slot;
 try{if(m&&sl===undefined){const ss=medSlots(m,day);if(ss.length===1)sl=ss[0]}}catch{}
 const was=m?doseLog(m,day,sl)?.status:null,r=await base.call(this,action,id,slot,...rest),now=m?doseLog(m,day,sl)?.status:null;
 if(m&&was!=='taken'&&now==='taken')meta.pdDoseUndo={id:m.id,slot:sl,day,petId:m.pet_id,mode:meta.mode,owner:meta.user?.id||null,at:Date.now(),label:m.name+(sl?' '+sl:'')};
 else if(now!=='taken'&&meta.pdDoseUndo?.id===id&&meta.pdDoseUndo?.slot===sl)meta.pdDoseUndo=null;
 try{pdDoseUndoPaint()}catch{}return r}}
{const base=pdAct;pdAct=async function(a,id){if(a!=='doseUndo')return base.call(this,a,id);const u=pdDoseUndoLive();
 if(!u){document.querySelectorAll('[data-pd-dose-undo]').forEach(n=>n.remove());throw Error(pdT('這筆已經變更，請在「查看已完成」裡調整','This entry has changed; adjust it under the completed list'))}
 await handleAction('dose',u.id,u.slot);if(!pdDoseUndoLive())toast(pdT('已復原：'+u.label+' 回到待吃藥','Undone: '+u.label+' is pending again'))}}
(()=>{const st=document.createElement('style');st.dataset.pdDoseUndo='';st.textContent='.pd-dose-undo{font-size:14px;display:flex;align-items:center;justify-content:space-between;gap:8px;flex-wrap:wrap;margin:8px 0}.pd-dose-undo .mini-button{min-height:44px;min-width:64px}';document.head.append(st)})();
void 0; /* keep the file's last value a non-function: tests that page.evaluate(app.js) would otherwise call it */
/* C200-125 (Boss 12/01「所有按鈕欄位不可以黏在一起」): separate buttons and fields keep at least 8px between them.
   Segmented switches (one control in a track: 回憶／活動, 7 天／30 天／全部, 分開／合併儲蓄) and tile panels (one box split by
   lines) are single controls and keep their look. Under 340px every 快記 row puts its label on top so four choices keep 8px. */
(()=>{const st=document.createElement('style');st.dataset.pdGap8='';st.textContent=
 ':root:root .pd-ql-ago,:root:root .pd-ql-ch,:root:root .pd-ql-pets{gap:8px}'+
 ':root:root .pd-more{margin-top:8px}'+
 ':root:root .observation-history>select+.segmented{margin-top:8px}'+
 /* C200-126: the same 8px in Claude's sheets: amount/goal chips under their field, 期間回顧 switches, home order ↑↓ */
 ':root:root .modal .insight-chips.quick-chips,:root:root .modal .insight-goal-presets{margin-top:8px}:root:root .r17-seg,:root:root .home-order-btns{gap:8px}'+
 /* date/time quick chips under every field, 自訂項目 rows, 計時 presets, 技能 chips, 出門清單 rows */
 ':root:root .r29-quick{gap:8px;margin-top:8px}:root:root .cp-extra-row,:root:root .r18-presets,:root:root .r17-chips,:root:root .r17-list{gap:8px}'+
 /* a form's last button directly above a two-button row (觀察趨勢「更新趨勢」 over 近 7／30 天) touched at 0px */
 ':root:root .modal form+.two-buttons{margin-top:8px}'+/* C200-136 */':root:root .modal form[data-form=appearance]+[data-action=displayPrefs]{margin-top:8px}';document.head.append(st)})();
/* C200-129: with two or more living pets, the sitter card and the vet pack open with the same pet chips as 快記, so the owner
   can switch pets without leaving and reopening. Switching goes through changePet (an open activity timer still blocks
   it) and rebuilds the sheet for that pet; if the text was edited, the first tap warns that the edits stay behind. */
const PD_SH_KIND={'照護交接卡':'careHandoff','看診準備包':'vetSummary'};
function pdShPets(sheet){const kind=PD_SH_KIND[meta.modal],pet=currentPet();if(!kind||!sheet||!pet||sheet.querySelector('[data-pd-shpets]'))return;
 const ps=(meta.state.pets||[]).filter(x=>!isMemorialPet(x));if(ps.length<2||isMemorialPet(pet))return;
 const top=sheet.querySelector('.modal-top');if(!top)return;const box=document.createElement('div');box.className='pd-ql-pets pd-sh-pets';box.dataset.pdShpets='';box.setAttribute('role','group');box.setAttribute('aria-label',pdT('換毛孩','Switch pet'));
 box.innerHTML=ps.map(x=>'<button type="button" class="mini-button pd-ql-pet'+(x.id===pet.id?' on':'')+'" data-pd-act="shPet" data-pd-id="'+esc(x.id)+'" aria-pressed="'+(x.id===pet.id)+'">'+esc(x.name)+'</button>').join('');top.after(box)}
{const base=enhanceShareSheet;enhanceShareSheet=function(sheet,...a){const r=base.call(this,sheet,...a);try{pdShPets(sheet)}catch{}return r}}
{const base=pdAct;pdAct=async function(a,id){if(a!=='shPet')return base.call(this,a,id);
 const kind=PD_SH_KIND[meta.modal],p=(meta.state.pets||[]).find(x=>x.id===id);if(!kind||!p||isMemorialPet(p)||id===currentPet()?.id)return;
 const sheet=document.querySelector('.modal'),box=sheet?.querySelector('#care-handoff-text'),st=sheet?._share,b=sheet?.querySelector('[data-pd-act=shPet][data-pd-id="'+id+'"]');
 const dirty=box&&st&&box.value!==st.generated;if(dirty&&b&&!b.dataset.pdArmed){b.dataset.pdArmed='1';toast(pdT('改過的文字不會帶過去；再按一次換成「'+p.name+'」','Your edits won’t carry over. Tap again to switch to “'+p.name+'”'));return}
 close();changePet(id);if(currentPet()?.id!==id)return;handleAction(kind);
 document.querySelector('.modal [data-pd-act=shPet][aria-pressed=true]')?.focus({preventScroll:true});pdLive(pdT('現在是「'+p.name+'」的'+meta.modal,'Now showing '+p.name))}}
/* C200-130: in the vet pack, 「從什麼時候開始」's four short picks (今天／昨天／3 天前／1 週前) share one row in equal widths and the long
   「依紀錄：…」 pick takes its own row; before, the long one made every pick full width (five stacked rows). */
(()=>{const st=document.createElement('style');st.dataset.pdShPets='';st.textContent='.modal .pd-sh-pets{margin:0 0 12px}'+
 ':root:root .modal .insight-chips:has(>[data-b20-vet=since]){display:grid;grid-template-columns:repeat(auto-fit,minmax(4.6em,1fr));gap:8px}'+
 ':root:root .modal .insight-chips:has(>[data-b20-vet=since])>*{width:auto;min-width:0;margin:0}:root:root .modal .insight-chips:has(>[data-b20-vet=since])>[data-b21-since]{grid-column:1/-1}';document.head.append(st)})();
/* C200-134: home's 今日待辦 card ends with one quick-log line for the current pet — 「📝 快記：今天已記 1／4」 plus a 「去記」
   button that opens 記一筆 at 快記. When everything is logged it says so and the button reads 「看看」. Nothing is saved here. */
function pdHomeQl(){const card=document.querySelector('#screen>.pd-today-card,#screen>.today-tasks');const old=document.querySelector('#screen [data-pd-home-ql]');
 const pet=currentPet();let ready=true;try{ready=observationsReady()}catch{}
 /* home that already shows the 今日快記 tiles needs no second entry (and stays where it was, clear of 「＋記一筆」) */
 if(!card||!pet||isMemorialPet(pet)||!ready||!pdQlRows().length||[...document.querySelectorAll('#screen .daily-observations,#screen .daily-shortcuts')].some(e=>e.getClientRects().length)){old?.remove();return}
 const rows=pdQlRows(),n=rows.length-pdQlOpen(pet,rows).length,all=n===rows.length;
 const txt=all?pdT('快記：今天都記了 ✅','Quick log: all done today ✅'):pdT('快記：今天已記 '+n+'／'+rows.length,'Quick log: '+n+' of '+rows.length+' today'),btn=all?pdT('看看','View'):pdT('去記','Log');
 const key=pet.id+'|'+txt+'|'+btn;if(old&&old.parentElement===card&&old.dataset.pdHomeQl===key&&card.lastElementChild===old)return;old?.remove();
 const w=pdEl('div','pd-home-ql'+(all?' done':''));w.dataset.pdHomeQl=key;const s=pdEl('span','pd-home-ql-t');s.textContent='📝 '+txt;
 const b=pdEl('button','mini-button pd-home-ql-b');b.type='button';b.dataset.pdAct='homeQl';b.textContent=btn;b.setAttribute('aria-label',btn+pdT('（快記）',' (quick log)'));w.append(s,b);card.append(w)}
{const base=pdAct;pdAct=async function(a,id){if(a==='homeQl'){pdFabSheet();setTimeout(()=>document.querySelector('.modal [data-pd-ql]')?.scrollIntoView({block:'start'}),60);return}return base.call(this,a,id)}}
{let q=false;const run=()=>{q=false;try{pdHomeQl()}catch(e){/* home line only */}};
 new MutationObserver(()=>{if(!q){q=true;queueMicrotask(run)}}).observe(document.body,{childList:true,subtree:true});run()}
(()=>{const s=document.createElement('style');s.dataset.pdHomeQlCss='';s.textContent=
 ':root:root .pd-home-ql{display:flex;align-items:center;justify-content:space-between;gap:8px;margin-top:12px;padding-top:12px;border-top:1px solid var(--line)}'+
 '.pd-home-ql-t{flex:1;min-width:0;font-size:14px;font-weight:700;overflow-wrap:anywhere}.pd-home-ql.done .pd-home-ql-t{color:var(--pd-done-ink)}'+
 ':root:root .pd-home-ql-b{flex:none;min-height:44px;min-width:64px;margin:0!important}'+/* the line sits at the card's bottom right, where the floating 「＋記一筆」 rests: keep its button clear of it */'html[data-pd-fab] #screen .pd-home-ql{width:calc(100% - 68px)}';document.head.append(s)})();
/* ===== UX consolidation (Boss 12/01: 以使用者角度合併重複、冗長的區塊；按鈕不刪，只換位置) =====
   U1 （不做）健康頁「照護跟進」維持獨立一張：三個入口是 GPT 功能的固定入口，收進摺疊會讓它們找不到，改提給 GPT 討論
   U2 基金頁「帳本工具」併入「基金小工具」，基金頁少一張工具卡；「原幣別帳本」補上圖示
   U3 「舊範本未保存原幣別…」只在真的有舊範本時出現（新使用者不會看到看不懂的提示）
   U4 （不做）活動歷史空白時的「補記活動」保留：和基金頁「存入第一筆基金」一樣是捲到下方時的就近捷徑
   U5 「活動統計」標題與「活動節奏」之間的空白收緊
   U6 基金頁「花費洞察」放進「本月統計」同一張卡；U7「逐筆保存原幣別…」說明跟著基金小工具卡 */
function pdUxMerge(s){
 if(meta.tab==='fund'){const to=s.querySelector(':scope>[data-pd-group=fund-tools] .pd-grid'),from=s.querySelector(':scope>[data-pd-group=fund-more]');
  if(to&&from){for(const n of [...from.querySelectorAll(':scope>.pd-grid>*')])to.append(n);from.remove();
   const btns=[...to.querySelectorAll('button')].filter(b=>!b.hidden);let i=0;for(const per of pdRows(btns.length))for(let k=0;k<per;k++){const b=btns[i++];if(b)b.style.gridColumn='span '+(6/per)}}
  const fc=s.querySelector('[data-action=fcOpen]');if(fc&&!fc.querySelector('.pd-chip')){const c=pdEl('span','pd-chip');c.dataset.tone='amber';c.setAttribute('aria-hidden','true');c.innerHTML=pdIc('coin');fc.prepend(c,' ')}
  /* U6 「花費洞察」 sits inside the 「本月統計」 card (one card about this month's money); U7 the original-currency caption follows its tile's card */
  const sum=s.querySelector(':scope>[data-fund-summary]'),ins=s.querySelector(':scope>[data-insight-panel=fund]');if(sum&&ins&&sum.nextElementSibling===ins){const w=pdEl('div','pd-ux-card');w.dataset.pdUxCard='fund-month';sum.before(w);w.append(sum,ins);ins.classList.add('pd-ux-sub')}
  const cap=s.querySelector(':scope>.fc-entry'),tools=s.querySelector(':scope>[data-pd-group=fund-tools]');if(cap&&tools&&!cap.querySelector('button:not([hidden])')&&tools.nextElementSibling!==cap){cap.classList.add('pd-ux-cap');tools.after(cap)}
  const note=s.querySelector('[data-ft] [data-fc-template-paused]');if(note){let old=[];try{old=typeof ftList==='function'?ftList():[]}catch(e){old=[]}const hide=!old.length;if(note.hidden!==hide)note.hidden=hide}}
}
{let q=false;const run=()=>{q=false;const s=document.getElementById('screen');if(s){try{pdUxMerge(s)}catch(e){/* layout only */}}};
 new MutationObserver(()=>{if(!q){q=true;queueMicrotask(run)}}).observe(document.body,{childList:true,subtree:true});run()}
(()=>{const s=document.createElement('style');s.dataset.pdUxMerge='';s.textContent=
 ':root:root .pd-stats>.insight-panel{padding-top:4px}:root:root .pd-ux-card{margin:0 0 var(--pd-gap,12px);padding:0;border:1px solid var(--line);border-radius:20px;background:var(--paper,#fff);overflow:hidden}:root:root .pd-ux-card>.insight-panel{margin:0;border:0;border-radius:0;box-shadow:none;background:none}:root:root .pd-ux-card>.pd-ux-sub{border-top:1px solid var(--line)}:root:root .pd-ux-cap{margin:-4px 4px var(--pd-gap,12px)}:root:root [data-pd-group=fund-tools] [data-action=fcOpen]{flex-direction:column}';
 document.head.append(s)})();
/* ===== 同一頁重畫時不跳位置；健康頁紀錄列的按鈕避開「＋記一筆」 (2026-12-23) =====
   render() empties the page and small add-ons put the rest back right after it. In between the page is shorter, so the browser
   pulled anyone near the end back up (about 130–260px), e.g. at the once-a-minute reminder refresh. An invisible spacer over the
   page keeps the old position reachable until the page is whole again, then goes away; nothing sets the scroll position. */
let pdKeepT=0,pdKeepLast='';
function pdKeepKey(){return JSON.stringify([meta.mode,meta.user?.id||null,currentPet()?.id||null,meta.tab])}
function pdKeepEnd(s){clearTimeout(pdKeepT);pdKeepT=0;delete s.dataset.pdKeep;s.style.removeProperty('--pd-keep')}
{const base=render;render=function(...a){let s=null;
 try{s=document.getElementById('screen');if(s){pdKeepEnd(s);
  if(s.scrollTop>0&&pdKeepLast===pdKeepKey()){s.style.setProperty('--pd-keep',s.scrollTop+'px');s.dataset.pdKeep='';pdKeepT=setTimeout(pdKeepEnd,60,s)}}}catch(e){/* position only */}
 try{return base.apply(this,a)}finally{try{pdKeepLast=pdKeepKey()}catch(e){/* position only */}}}}
(()=>{const s=document.createElement('style');s.dataset.pdRowClear='';s.textContent=
 /* laid over the page from its top, not added below it: the page then reaches the old position and never further, so nothing brought into view now jumps when the spacer goes.
    100% is the height of the visible part at that moment (the bars around it change size while a redraw is being translated). */
 '#screen[data-pd-keep]{overflow-anchor:none;position:relative}#screen[data-pd-keep]::after{content:"";display:block;position:absolute;top:0;left:0;width:1px;height:calc(var(--pd-keep,0px) + 100%);pointer-events:none}'+
 /* 「＋記一筆」 covers the last 56px + 16px of the screen; a row's inner edge is 33px in, so 44px more clears it. The pencil moves under the text when the text would get too narrow. */
 'html[data-pd-fab] #screen .entry:has(>.entry-end>[data-action=editHealth]){flex-wrap:wrap;row-gap:6px}'+
 'html[data-pd-fab] #screen .entry:has(>.entry-end>[data-action=editHealth])>.entry-text{flex:1 1 0;min-width:min(60%,9em)}'+
 'html[data-pd-fab] #screen .entry>.entry-end:has(>[data-action=editHealth]){margin-left:auto;margin-right:44px}'+
 'html[data-pd-fab] #screen .observation-history .entry>.entry-end:has(>button){padding-right:44px}';
 document.head.append(s)})();
