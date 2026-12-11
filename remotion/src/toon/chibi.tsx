import React from 'react';

// Characters drawn in code to match the host's art: thick navy outline, flat fills,
// one shade tone clipped inside each form, a cream rim light on the right edge.

export const LINE = '#0d1222';
export const LW = 14;

let uid = 0;
const useId = (p: string) => React.useMemo(() => `${p}${uid++}`, [p]);

// A filled form with outline; children are clipped inside it (shade, highlights, patterns).
export const Form: React.FC<{d: string; fill: string; lw?: number; children?: React.ReactNode}> = ({d, fill, lw = LW, children}) => {
  const id = useId('cf');
  return (
    <g>
      <clipPath id={id}><path d={d} /></clipPath>
      <path d={d} fill={fill} />
      <g clipPath={`url(#${id})`}>{children}</g>
      <path d={d} fill="none" stroke={LINE} strokeWidth={lw} strokeLinejoin="round" strokeLinecap="round" />
    </g>
  );
};

const Eye: React.FC<{cx: number; cy: number; rx: number; ry: number; look?: [number, number]; lid?: number; iris?: string}> = ({
  cx, cy, rx, ry, look = [0, 0], lid = 0, iris = '#16223c',
}) => {
  const d = `M ${cx - rx} ${cy} A ${rx} ${ry} 0 1 1 ${cx + rx} ${cy} A ${rx} ${ry} 0 1 1 ${cx - rx} ${cy} Z`;
  const px = cx + look[0], py = cy + look[1];
  return (
    <Form d={d} fill="#fbfcff" lw={LW - 2}>
      <ellipse cx={cx} cy={cy - ry * 0.75} rx={rx * 1.1} ry={ry * 0.5} fill="#c5d3ea" />
      <ellipse cx={px} cy={py} rx={rx * 0.62} ry={ry * 0.66} fill={iris} />
      <ellipse cx={px} cy={py + ry * 0.28} rx={rx * 0.4} ry={ry * 0.3} fill="#2f5d7a" opacity={0.8} />
      <circle cx={px - rx * 0.22} cy={py - ry * 0.3} r={rx * 0.2} fill="#fff" />
      {lid > 0 && <rect x={cx - rx - 5} y={cy - ry - 5} width={rx * 2 + 10} height={ry * 2 * lid + 5} fill="#f1a98a" />}
      {lid > 0 && <path d={`M ${cx - rx} ${cy - ry + ry * 2 * lid} H ${cx + rx}`} stroke={LINE} strokeWidth={LW - 2} />}
    </Form>
  );
};

const SKIN = '#f8b186';
const SKIN_SH = '#e58c6c';
const RIM = '#fde3c4';

// Auguste Duméril, c. 1864: bald crown, white side hair, black frock coat, red waistcoat.
// Canvas 900 x 1700, feet near y = 1680. `arm` raises the magnifier (0..1), `look` moves the pupils.
export const DumerilChibi: React.FC<{arm?: number; look?: [number, number]; lid?: number; step?: number}> = ({arm = 1, look = [-14, 10], lid = 0.22, step = 0}) => {
  const head = 'M 186 330 C 190 180 320 104 452 104 C 590 104 716 184 720 334 C 760 420 748 540 664 612 C 606 664 530 684 452 684 C 372 684 298 664 240 612 C 156 540 144 420 186 330 Z';
  const coat = 'M 300 668 C 236 684 204 740 200 840 C 196 1000 176 1160 138 1290 C 220 1352 380 1372 452 1372 C 524 1372 684 1352 766 1290 C 728 1160 708 1000 704 840 C 700 740 668 684 602 668 C 560 720 340 720 300 668 Z';
  const hx = 150 - arm * 40, hy = 1010 - arm * 190; // hand holding the magnifier
  const armL = `M 232 760 C 150 800 110 900 ${hx - 20} ${hy + 10} C ${hx - 30} ${hy + 70} ${hx + 60} ${hy + 90} ${hx + 80} ${hy + 40} C 190 960 260 900 300 850 Z`;
  const armR = 'M 668 760 C 760 800 800 920 792 1080 C 790 1130 720 1134 712 1084 C 706 980 660 900 620 850 Z';
  const lift = Math.max(0, step) * 26, lift2 = Math.max(0, -step) * 26;
  return (
    <g>
      {/* legs */}
      <Form d={`M 322 1280 C 312 1400 322 1500 306 ${1596 - lift} L 432 ${1596 - lift} C 436 1500 444 1400 448 1280 Z`} fill="#6d7589">
        <path d={`M 300 1270 L 290 1620 L 350 1620 C 356 1500 350 1400 362 1270 Z`} fill="#565d70" />
        <path d={`M 372 1500 Q 400 1516 428 1504`} stroke="#565d70" strokeWidth={9} fill="none" strokeLinecap="round" />
      </Form>
      <Form d={`M 456 1280 C 460 1400 468 1500 472 ${1596 - lift2} L 598 ${1596 - lift2} C 582 1500 592 1400 582 1280 Z`} fill="#6d7589">
        <path d={`M 450 1270 L 466 1620 L 516 1620 C 508 1500 506 1400 502 1270 Z`} fill="#565d70" />
        <path d={`M 520 1504 Q 552 1518 584 1500`} stroke="#565d70" strokeWidth={9} fill="none" strokeLinecap="round" />
      </Form>
      <Form d={`M 250 ${1670 - lift} C 240 ${1610 - lift} 300 ${1566 - lift} 372 ${1568 - lift} C 420 ${1568 - lift} 446 ${1590 - lift} 446 ${1670 - lift} Z`} fill="#1b2030"><path d={`M 280 ${1616 - lift} Q 320 ${1590 - lift} 380 ${1592 - lift}`} stroke="#4a5470" strokeWidth={12} fill="none" strokeLinecap="round" /></Form>
      <Form d={`M 654 ${1670 - lift2} C 664 ${1610 - lift2} 604 ${1566 - lift2} 532 ${1568 - lift2} C 484 ${1568 - lift2} 458 ${1590 - lift2} 458 ${1670 - lift2} Z`} fill="#1b2030"><path d={`M 524 ${1592 - lift2} Q 584 ${1590 - lift2} 624 ${1616 - lift2}`} stroke="#4a5470" strokeWidth={12} fill="none" strokeLinecap="round" /></Form>
      {/* far arm */}
      <Form d={armR} fill="#262c3f"><path d="M 668 760 C 700 900 700 1000 700 1140 L 640 1140 L 600 840 Z" fill="#171c2b" /></Form>
      <Form d="M 706 1070 C 700 1150 730 1180 760 1176 C 800 1170 806 1110 796 1066 Z" fill={SKIN}><path d="M 700 1060 L 730 1190 L 700 1190 Z" fill={SKIN_SH} /></Form>
      {/* coat */}
      <Form d={coat} fill="#262c3f">
        <path d="M 180 700 L 300 700 C 250 900 250 1100 230 1380 L 120 1380 Z" fill="#171c2b" />
        <path d="M 700 760 C 720 900 740 1100 760 1300" stroke="#46506e" strokeWidth={16} fill="none" />
        {/* waistcoat + shirt in the V */}
        <path d="M 372 690 L 452 1130 L 532 690 Z" fill="#b83a35" />
        <path d="M 372 690 L 452 1130 L 440 690 Z" fill="#932a2c" />
        <path d="M 404 680 L 452 800 L 500 680 Z" fill="#f4f1ea" />
        {[860, 940, 1020].map((y) => <circle key={y} cx={452} cy={y} r={13} fill="#f2c14e" stroke={LINE} strokeWidth={6} />)}
        {/* lapels */}
        <path d="M 330 676 L 372 690 L 452 1130 L 430 1180 L 300 900 Z" fill="#30384f" stroke={LINE} strokeWidth={10} strokeLinejoin="round" />
        <path d="M 574 676 L 532 690 L 452 1130 L 474 1180 L 604 900 Z" fill="#30384f" stroke={LINE} strokeWidth={10} strokeLinejoin="round" />
        <path d="M 452 1130 L 452 1380" stroke={LINE} strokeWidth={10} />
        <path d="M 250 1120 Q 262 1230 236 1330 M 648 1110 Q 640 1230 672 1334 M 560 1220 Q 556 1300 568 1356" stroke="#12172a" strokeWidth={9} fill="none" strokeLinecap="round" />
        <path d="M 520 1180 L 610 1168 L 606 1196 L 520 1206 Z" fill="#171c2b" />
      </Form>
      {/* collar + bow tie */}
      <Form d="M 372 640 L 344 730 L 430 716 L 452 668 L 474 716 L 560 730 L 532 640 Z" fill="#f7f5ef" lw={11}><path d="M 372 640 L 344 730 L 400 722 L 410 650 Z" fill="#cfd4dd" /></Form>
      <Form d="M 452 722 L 378 692 L 378 770 Z M 452 722 L 526 692 L 526 770 Z" fill="#1b2030" lw={10} />
      <circle cx={452} cy={726} r={17} fill="#30384f" stroke={LINE} strokeWidth={9} />
      {/* side hair behind the head */}
      <Form d="M 196 300 C 110 300 80 380 112 430 C 76 470 100 540 150 546 C 150 590 210 610 240 570 L 250 320 Z" fill="#f3f5f9"><path d="M 90 470 C 130 520 170 560 250 600 L 100 620 Z" fill="#c4cedd" /></Form>
      <Form d="M 710 300 C 796 300 826 380 794 430 C 830 470 806 540 756 546 C 756 590 696 610 666 570 L 656 320 Z" fill="#f3f5f9"><path d="M 816 470 C 776 520 736 560 656 600 L 806 620 Z" fill="#c4cedd" /></Form>
      {/* ears */}
      <Form d="M 190 400 C 120 380 104 470 140 510 C 160 534 196 526 204 500 Z" fill={SKIN}><path d="M 150 430 Q 180 450 168 496" stroke={SKIN_SH} strokeWidth={12} fill="none" /></Form>
      <Form d="M 716 400 C 786 380 802 470 766 510 C 746 534 710 526 702 500 Z" fill={SKIN}><path d="M 756 430 Q 726 450 738 496" stroke={SKIN_SH} strokeWidth={12} fill="none" /></Form>
      {/* head */}
      <Form d={head} fill={SKIN}>
        <path d="M 150 520 C 250 700 650 700 760 520 L 760 720 L 150 720 Z" fill={SKIN_SH} opacity={0.75} />
        <path d="M 690 190 C 760 300 750 470 690 580" stroke={RIM} strokeWidth={26} fill="none" strokeLinecap="round" />
        <ellipse cx={380} cy={190} rx={120} ry={40} fill="#fcc9a4" transform="rotate(-14 380 190)" />
        <ellipse cx={262} cy={520} rx={54} ry={34} fill="#f0957c" opacity={0.55} />
        <ellipse cx={640} cy={520} rx={54} ry={34} fill="#f0957c" opacity={0.55} />
      </Form>
      {/* forehead lines */}
      <path d="M 370 236 Q 452 222 534 236" stroke={SKIN_SH} strokeWidth={9} fill="none" strokeLinecap="round" />
      <path d="M 394 270 Q 452 260 510 270" stroke={SKIN_SH} strokeWidth={9} fill="none" strokeLinecap="round" />
      <Eye cx={350} cy={424} rx={66} ry={80} look={look} lid={lid} />
      <Eye cx={554} cy={424} rx={62} ry={78} look={look} lid={lid} />
      {/* bushy brows */}
      <Form d="M 266 338 C 300 290 380 296 420 330 C 424 350 408 356 390 348 C 350 334 310 340 284 362 C 266 366 258 352 266 338 Z" fill="#f3f5f9" lw={10} />
      <Form d="M 638 338 C 604 290 524 296 484 330 C 480 350 496 356 514 348 C 554 334 594 340 620 362 C 638 366 646 352 638 338 Z" fill="#f3f5f9" lw={10} />
      {/* nose + mouth */}
      <path d="M 440 470 C 420 520 440 548 476 536" stroke={LINE} strokeWidth={11} fill="none" strokeLinecap="round" />
      <path d="M 388 604 Q 452 586 520 606" stroke={LINE} strokeWidth={12} fill="none" strokeLinecap="round" />
      <path d="M 516 594 Q 530 604 522 618" stroke={LINE} strokeWidth={10} fill="none" strokeLinecap="round" />
      {/* near arm + magnifier */}
      <g>
        <g transform={`translate(${hx + 20} ${hy + 30}) rotate(-38)`}>
          <Form d="M -22 -40 L 22 -40 L 26 -230 L -26 -230 Z" fill="#b9813f" lw={11}><rect x={-30} y={-240} width={22} height={220} fill="#8d5c2a" /></Form>
          <circle cx={0} cy={-360} r={128} fill="#7fd9e4" opacity={0.55} />
          <path d="M -80 -400 Q -40 -450 20 -452" stroke="#fff" strokeWidth={18} fill="none" strokeLinecap="round" opacity={0.85} />
          <circle cx={0} cy={-360} r={128} fill="none" stroke={LINE} strokeWidth={40} />
          <circle cx={0} cy={-360} r={128} fill="none" stroke="#e9b949" strokeWidth={22} />
          <path d="M -90 -270 A 128 128 0 0 1 -126 -380" stroke="#b9862a" strokeWidth={22} fill="none" />
        </g>
        <Form d={armL} fill="#262c3f"><path d={`M 232 760 C 150 800 110 900 ${hx - 20} ${hy + 10} L ${hx + 10} ${hy + 30} C 150 900 200 820 250 790 Z`} fill="#171c2b" /></Form>
        <Form d={`M ${hx - 34} ${hy + 6} C ${hx - 60} ${hy - 50} ${hx - 10} ${hy - 80} ${hx + 30} ${hy - 60} C ${hx + 70} ${hy - 70} ${hx + 100} ${hy - 20} ${hx + 76} ${hy + 30} C ${hx + 50} ${hy + 70} ${hx - 10} ${hy + 60} ${hx - 34} ${hy + 6} Z`} fill={SKIN}>
          <path d={`M ${hx - 60} ${hy + 20} L ${hx + 90} ${hy + 50} L ${hx + 60} ${hy + 90} L ${hx - 50} ${hy + 70} Z`} fill={SKIN_SH} />
        </Form>
        <path d={`M ${hx - 4} ${hy - 30} Q ${hx + 30} ${hy - 20} ${hx + 40} ${hy + 10}`} stroke={LINE} strokeWidth={9} fill="none" strokeLinecap="round" />
      </g>
    </g>
  );
};

// Axolotl (larval salamander) in the same art. Canvas 1000 x 640, faces left. `sway` -1..1 moves gills and tail.
export const AxolotlChibi: React.FC<{sway?: number; body?: string; blink?: boolean}> = ({sway = 0, body = '#9bb24e', blink = false}) => {
  const sh = '#6f8a37', belly = '#cfdc8c';
  const gill = (x: number, y: number, rot: number, len: number, k: number) => {
    const n = 5;
    let d = 'M -16 0';
    for (let i = 0; i < n; i++) { const y0 = -(i * len) / n, y1 = -((i + 1) * len) / n; d += ` Q ${-70 + i * 6} ${(y0 + y1) / 2 - 6} -16 ${y1}`; }
    d += ` Q 0 ${-len - 34} 16 ${-len}`;
    for (let i = n - 1; i >= 0; i--) { const y0 = -(i * len) / n, y1 = -((i + 1) * len) / n; d += ` Q ${70 - i * 6} ${(y0 + y1) / 2 - 6} 16 ${y0}`; }
    d += ' Z';
    return (
      <g transform={`translate(${x} ${y}) rotate(${rot + sway * 7 * k})`}>
        <Form d={d} fill="#e2547f" lw={11}>
          <path d={`M -90 10 L -2 10 L -2 ${-len - 40} L -90 ${-len - 40} Z`} fill="#b93565" />
          <path d={`M 0 0 L 0 ${-len}`} stroke="#8f2148" strokeWidth={12} strokeLinecap="round" />
        </Form>
      </g>
    );
  };
  const tail = `M 560 300 C 700 250 840 ${250 + sway * 30} 960 ${330 + sway * 60} C 860 ${380 + sway * 30} 720 440 560 430 Z`;
  return (
    <g>
      {/* tail fin + tail */}
      <Form d={`M 520 250 C 680 170 860 ${190 + sway * 30} 972 ${326 + sway * 60} C 860 ${440 + sway * 30} 700 480 540 460 Z`} fill="#c9d77c" lw={12}>
        <path d={`M 600 250 L 640 330 M 700 226 L 730 330 M 800 240 L 810 340`} stroke="#a9ba5a" strokeWidth={9} />
      </Form>
      <Form d={tail} fill={body} lw={12}><path d="M 540 400 C 700 420 840 380 960 350 L 960 460 L 540 460 Z" fill={sh} /></Form>
      {/* far legs */}
      <Form d="M 470 450 C 462 520 440 548 404 556 C 392 580 420 596 446 588 C 500 580 528 530 530 460 Z" fill={sh} lw={12} />
      {/* gills behind head, far side */}
      {gill(330, 150, -8, 150, 1)}
      {gill(420, 170, 28, 140, -1)}
      {gill(250, 180, -44, 140, 1)}
      {/* body */}
      <Form d="M 330 250 C 460 220 600 250 640 340 C 660 420 600 480 480 490 C 400 496 320 480 300 440 Z" fill={body}>
        <path d="M 300 430 C 400 470 560 470 660 400 L 660 520 L 300 520 Z" fill={belly} />
        <ellipse cx={520} cy={300} rx={26} ry={16} fill={sh} /><ellipse cx={590} cy={350} rx={20} ry={13} fill={sh} /><ellipse cx={450} cy={280} rx={16} ry={10} fill={sh} />
      </Form>
      {/* near legs */}
      <g transform="translate(590 440) scale(-1 1)">
        <Form d="M -34 0 C -40 60 -30 92 -64 108 C -92 122 -84 152 -50 150 C -40 162 -14 162 -6 148 C 14 156 38 144 34 122 C 42 80 40 40 38 0 Z" fill={body} lw={12}>
          <path d="M -100 100 L 60 100 L 60 170 L -100 170 Z" fill={sh} opacity={0.7} />
        </Form>
        <path d="M -50 150 L -46 128 M -6 148 L -6 126" stroke={LINE} strokeWidth={8} strokeLinecap="round" />
      </g>
      <g transform="translate(350 440)">
        <Form d="M -34 0 C -40 60 -30 92 -64 108 C -92 122 -84 152 -50 150 C -40 162 -14 162 -6 148 C 14 156 38 144 34 122 C 42 80 40 40 38 0 Z" fill={body} lw={12}>
          <path d="M -100 100 L 60 100 L 60 170 L -100 170 Z" fill={sh} opacity={0.7} />
        </Form>
        <path d="M -50 150 L -46 128 M -6 148 L -6 126" stroke={LINE} strokeWidth={8} strokeLinecap="round" />
      </g>
      {/* head */}
      <Form d="M 60 330 C 50 220 150 150 270 150 C 400 150 470 240 464 340 C 458 440 370 500 260 500 C 150 500 68 440 60 330 Z" fill={body}>
        <path d="M 40 400 C 140 520 380 520 480 390 L 480 540 L 40 540 Z" fill={belly} />
        <path d="M 420 200 C 470 280 460 380 410 450" stroke="#d6e59a" strokeWidth={22} fill="none" strokeLinecap="round" />
        <ellipse cx={220} cy={196} rx={80} ry={26} fill="#b7cb68" transform="rotate(-8 220 196)" />
        <ellipse cx={330} cy={220} rx={18} ry={11} fill={sh} /><ellipse cx={380} cy={260} rx={13} ry={9} fill={sh} />
        <ellipse cx={130} cy={404} rx={40} ry={24} fill="#e9857f" opacity={0.5} /><ellipse cx={372} cy={404} rx={40} ry={24} fill="#e9857f" opacity={0.5} />
      </Form>
      {blink ? (
        <g stroke={LINE} strokeWidth={13} fill="none" strokeLinecap="round"><path d="M 110 330 Q 150 356 190 330" /><path d="M 300 330 Q 340 356 380 330" /></g>
      ) : (
        <g>
          <Eye cx={150} cy={318} rx={46} ry={54} look={[-6, 4]} iris="#141b2e" />
          <Eye cx={340} cy={318} rx={46} ry={54} look={[-6, 4]} iris="#141b2e" />
        </g>
      )}
      <path d="M 150 420 Q 246 470 348 420" stroke={LINE} strokeWidth={13} fill="none" strokeLinecap="round" />
      <path d="M 342 408 Q 358 418 350 434" stroke={LINE} strokeWidth={10} fill="none" strokeLinecap="round" />
      {/* near gills on top */}
      {gill(150, 190, -70, 150, -1)}
      {gill(440, 250, 62, 150, 1)}
    </g>
  );
};
