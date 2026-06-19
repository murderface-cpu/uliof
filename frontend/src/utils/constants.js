// Shared constants — settlement zones, case types, severity, status

export const SETTLEMENT_ZONES = [
  { value: 'kaptembwo', labelEn: 'Kaptembwo', labelSw: 'Kaptembwo' },
  { value: 'rhonda', labelEn: 'Rhonda', labelSw: 'Rhonda' },
  { value: 'mwariki', labelEn: 'Mwariki', labelSw: 'Mwariki' },
  { value: 'kivumbini', labelEn: 'Kivumbini', labelSw: 'Kivumbini' },
  { value: 'flamingo', labelEn: 'Flamingo', labelSw: 'Flamingo' },
  { value: 'other', labelEn: 'Other / Not Listed', labelSw: 'Nyingine' },
]

export const CASE_TYPES = [
  { value: 'gbv', icon: '⚠️' },
  { value: 'land', icon: '🏠' },
  { value: 'custody', icon: '👶' },
  { value: 'economic', icon: '💰' },
  { value: 'health', icon: '🩺' },
  { value: 'child_rights', icon: '🧒' },
  { value: 'other', icon: '📋' },
]

export const CASE_STATUSES = [
  'intake', 'assessment', 'active', 'referred', 'escalated', 'resolved', 'closed',
]

export const SEVERITIES = ['low', 'medium', 'high', 'critical']

export const ORG_TYPES = [
  { value: 'legal_aid', label: 'Legal Aid' },
  { value: 'shelter', label: 'Shelter' },
  { value: 'hospital', label: 'Hospital / Clinic' },
  { value: 'police', label: 'Police' },
  { value: 'ngo', label: 'NGO' },
  { value: 'cbo', label: 'CBO' },
  { value: 'government', label: 'Government' },
  { value: 'other', label: 'Other' },
]

export const CASE_STATUS_COLORS = {
  intake: 'badge-basalt',
  assessment: 'badge-amber',
  active: 'badge-teal',
  referred: 'badge-clay',
  escalated: 'badge-red',
  resolved: 'badge-teal',
  closed: 'badge-basalt',
}

export const SEVERITY_COLORS = {
  low: 'badge-basalt',
  medium: 'badge-amber',
  high: 'badge-amber',
  critical: 'badge-red',
}

export const ROLES = [
  { value: 'superadmin', label: 'Super Admin' },
  { value: 'content_manager', label: 'Content Manager' },
  { value: 'case_officer', label: 'Case Officer' },
  { value: 'field_officer', label: 'Field Officer' },
  { value: 'paralegal', label: 'Paralegal' },
  { value: 'partner_org', label: 'Partner Organisation' },
  { value: 'donor', label: 'Donor' },
  { value: 'public', label: 'Public' },
]

// Nakuru city centre coordinates for map default view
export const NAKURU_CENTER = { lat: -0.286389, lng: 36.817223 }
export const DEFAULT_MAP_ZOOM = 12

// Polygons approximating settlement zone boundaries (Nakuru informal settlements)
export const SETTLEMENT_POLYGONS = [
  {
    zone: 'kaptembwo',
    name: 'Kaptembwo',
    coords: [
      [-0.280, 36.078], [-0.295, 36.078], [-0.295, 36.092], [-0.280, 36.092],
    ],
  },
  {
    zone: 'rhonda',
    name: 'Rhonda',
    coords: [
      [-0.286, 36.064], [-0.296, 36.064], [-0.296, 36.076], [-0.286, 36.076],
    ],
  },
  {
    zone: 'mwariki',
    name: 'Mwariki',
    coords: [
      [-0.276, 36.070], [-0.286, 36.070], [-0.286, 36.082], [-0.276, 36.082],
    ],
  },
  {
    zone: 'kivumbini',
    name: 'Kivumbini',
    coords: [
      [-0.282, 36.078], [-0.292, 36.078], [-0.292, 36.090], [-0.282, 36.090],
    ],
  },
  {
    zone: 'flamingo',
    name: 'Flamingo',
    coords: [
      [-0.272, 36.084], [-0.282, 36.084], [-0.282, 36.096], [-0.272, 36.096],
    ],
  },
]
