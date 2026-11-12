/* Tailwind CDN 설정 — cdn.tailwindcss.com 스크립트 다음에 불러오세요 */
if (window.tailwind) tailwind.config = {
    theme: {
      extend: {
        colors: {
          metal: { 950: '#0B0C0E', 900: '#111316', 800: '#131518', 700: '#15171A', 600: '#1B1E22', 500: '#23262B' },
          line: { DEFAULT: '#2A2E34', strong: '#3A4048' },
          ink: { DEFAULT: '#ECEEF1', soft: '#D5D9DE', sub: '#A2A8B0' },
          led: { blue: '#3DB8FF', 'blue-soft': '#8FD6FF', orange: '#FF9A3C', 'orange-soft': '#FFC08A' },
          wood: { light: '#6E4529', dark: '#3F2414' }
        },
        fontFamily: {
          sans: ['"Noto Sans KR"', 'system-ui', 'sans-serif'],
          display: ['"Space Grotesk"', '"Noto Sans KR"', 'sans-serif'],
          mono: ['"JetBrains Mono"', 'ui-monospace', 'monospace']
        }
      }
    }
  };
