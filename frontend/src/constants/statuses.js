export const USER_STATUS = {
  ACTIVE: 1,
  INACTIVE: 0,
}

export const STATUS_OPTIONS = [
  { value: USER_STATUS.ACTIVE, label: 'Активний' },
  { value: USER_STATUS.INACTIVE, label: 'Неактивний' },
]

export const STATUS_LABELS = {
  [USER_STATUS.ACTIVE]: 'Активний',
  [USER_STATUS.INACTIVE]: 'Неактивний',
}
