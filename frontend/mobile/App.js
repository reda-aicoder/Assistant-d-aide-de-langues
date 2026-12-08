import { StatusBar } from 'expo-status-bar'
import { StyleSheet, Text, View } from 'react-native'
import { LANGUAGES, LEVELS } from '../shared/constants.js'

export default function App() {
  return (
    <View style={styles.container}>
      <Text style={styles.brand}>Parlo</Text>
      <Text style={styles.title}>Assistant d’aide en langues</Text>
      <Text style={styles.description}>
        Pratique le français et l’anglais à ton rythme.
      </Text>

      <Text style={styles.languages}>
        {LANGUAGES.map((language) => language.label).join(' · ')}
      </Text>
      <Text style={styles.levels}>
        Niveaux : {LEVELS.join(' · ')}
      </Text>

      <Text style={styles.note}>Un espace encourageant et sans jugement.</Text>
      <StatusBar style="dark" />
    </View>
  )
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    alignItems: 'center',
    justifyContent: 'center',
    backgroundColor: '#f8fafc',
    padding: 28,
  },
  brand: {
    color: '#176b62',
    fontSize: 18,
    fontWeight: '700',
    marginBottom: 28,
  },
  title: {
    color: '#172b36',
    fontSize: 28,
    fontWeight: '700',
    textAlign: 'center',
  },
  description: {
    color: '#526773',
    fontSize: 17,
    lineHeight: 25,
    marginTop: 16,
    textAlign: 'center',
  },
  languages: {
    color: '#176b62',
    fontSize: 16,
    fontWeight: '600',
    marginTop: 24,
  },
  levels: {
    color: '#526773',
    fontSize: 14,
    marginTop: 10,
  },
  note: {
    color: '#176b62',
    fontSize: 14,
    marginTop: 24,
  },
})