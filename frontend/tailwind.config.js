/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{vue,js,ts,jsx,tsx}'],
  theme: {
    extend: {
      colors: {
        // Haki Yetu brand palette (Section 7.1)
        clay: {
          50: '#FAF1EA',
          100: '#F2DFCE',
          200: '#E5C2A1',
          300: '#D7A476',
          400: '#C47A52',  // primary accent
          500: '#A8623D',
          600: '#8C4D2C',
          700: '#6E3A21',
          800: '#5C2F14',  // dark accent
          900: '#3F1F0D',
        },
        teal: {
          50: '#E6F4F2',
          100: '#C0E2DD',
          200: '#8FCDC4',
          300: '#5DB7AB',
          400: '#1D9E8C',  // success / teal CTA
          500: '#168578',
          600: '#0F6B61',
          700: '#0A544C',
          800: '#063F38',
          900: '#032A26',
        },
        amber: {
          50: '#FDF6E3',
          100: '#FAE9B8',
          200: '#F5D78A',
          300: '#EFB84A',  // warning / highlight
          400: '#D69E2D',
          500: '#B0821C',
          600: '#876310',
          700: '#5E4509',
          800: '#3A2B05',
          900: '#1E1502',
        },
        ivory: {
          50: '#FBF8EE',
          100: '#F7F2E2',  // page background
          200: '#EFE6CC',
          300: '#E4D6AE',
        },
        basalt: {
          50: '#EFEDE9',
          100: '#D8D4CC',
          200: '#B8B1A4',
          300: '#9A9285',
          400: '#7C746A',
          500: '#6B6760',  // muted text
          600: '#4F4A42',
          700: '#36322C',
          800: '#26221D',
          900: '#1A1815',  // body text
        },
      },
      fontFamily: {
        display: ['"Playfair Display"', 'Georgia', 'serif'],
        sans: ['Inter', 'system-ui', 'sans-serif'],
      },
      borderRadius: {
        DEFAULT: '4px',
        sm: '3px',
        md: '4px',
        lg: '6px',
        xl: '8px',
      },
      maxWidth: {
        container: '1280px',
      },
      boxShadow: {
        card: '0 1px 3px rgba(26, 24, 21, 0.06), 0 1px 2px rgba(26, 24, 21, 0.04)',
        'card-hover': '0 4px 12px rgba(26, 24, 21, 0.08), 0 2px 4px rgba(26, 24, 21, 0.06)',
      },
    },
  },
  plugins: [],
}
