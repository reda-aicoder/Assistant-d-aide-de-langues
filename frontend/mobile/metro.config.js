const path = require('node:path')
const { getDefaultConfig } = require('expo/metro-config')

const config = getDefaultConfig(__dirname)
const sharedPath = path.resolve(__dirname, '../shared')

config.watchFolders = [...(config.watchFolders ?? []), sharedPath]

module.exports = config