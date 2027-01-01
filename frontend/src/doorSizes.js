// Standard sizes of a single door, in meters. Every new request starts with STANDARD_SIZE.
export const WIDTHS = [0.7, 0.8, 0.9, 1]
export const HEIGHTS = [2, 2.1, 2.2]
export const THICKNESSES = [0.04, 0.045, 0.05]
export const FRAME_DEPTHS = [0.1, 0.15, 0.2] // as thick as the wall

export const STANDARD_SIZE = { door_width: 0.8, door_height: 2.1, door_thickness: 0.045, frame_thickness: 0.15 }

export const inCentimeters = (meters) => `${Math.round(meters * 1000) / 10} cm`
