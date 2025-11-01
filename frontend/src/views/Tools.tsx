import { useEffect, useState } from 'react'
import { Box, Heading, Stack, Text } from '@chakra-ui/react'
import { Tools } from '../api'

export default function ToolsView() {
  const [items, setItems] = useState<any[]>([])
  useEffect(() => { Tools.list().then(setItems) }, [])
  return (
    <Stack p={4} spacing={4}>
      <Heading size="md">Tools</Heading>
      <Stack>
        {items.map(t => (
          <Box key={t.id} p={3} borderWidth="1px" borderRadius="md">
            <Text fontWeight="bold">{t.name} v{t.version}</Text>
            <Text color="gray.600">{t.description}</Text>
            <Text fontSize="sm" color="gray.500">{t.entrypoint}</Text>
          </Box>
        ))}
      </Stack>
    </Stack>
  )
}

