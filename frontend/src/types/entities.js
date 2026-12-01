/**
 * @typedef {'admin' | 'user'} UserRole
 * @typedef {1 | 0} UserStatus
 *
 * @typedef {Object} UserMe
 * @property {number} id
 * @property {string} full_name
 * @property {string} phone
 * @property {string} login
 * @property {string | null} photo
 * @property {UserRole} role
 * @property {UserStatus} status
 *
 * @typedef {Object} UserItem
 * @property {number} id
 * @property {string} full_name
 * @property {string} phone
 * @property {string} login
 * @property {string | null} photo
 * @property {UserRole} role
 * @property {UserStatus} status
 * @property {number} clients_count
 * @property {number} sources_count
 * @property {number} passwords_count
 *
 * @typedef {Object} SourceItem
 * @property {number} id
 * @property {string} name
 * @property {string | null} logo
 * @property {number} passwords_count
 *
 * @typedef {Object} ClientItem
 * @property {number} id
 * @property {string} full_name
 * @property {string} phone
 * @property {number} sources_count
 * @property {number} passwords_count
 *
 * @typedef {Object} PasswordItem
 * @property {number} id
 * @property {number} source_id
 * @property {string} source_name
 * @property {string | null} source_logo
 * @property {number | null} client_id
 * @property {string | null} client_name
 * @property {string} login
 * @property {string} password
 * @property {string | null} comment
 * @property {number} users_count
 *
 * @typedef {Object} PasswordAccessUser
 * @property {number} user_id
 * @property {string} full_name
 * @property {string} phone
 * @property {string} login
 * @property {string} created_at
 */
export {}
