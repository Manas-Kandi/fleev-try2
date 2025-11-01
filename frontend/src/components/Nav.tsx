import { Box, Flex, Heading, HStack, Button } from '@chakra-ui/react'

export default function Nav({ onTab, tab }: { onTab: (t: string) => void; tab: string }) {
  const tabs = [
    { key: 'goals', label: 'Goals' },
    { key: 'activity', label: 'Activity' },
    { key: 'tools', label: 'Tools' },
    { key: 'approvals', label: 'Approvals' },
  ]
  return (
    <Box bg="gray.800" color="white" p={3}>
      <Flex align="center" justify="space-between">
        <Heading size="md">Fleev Dashboard</Heading>
        <HStack>
          {tabs.map(t => (
            <Button key={t.key} size="sm" variant={tab === t.key ? 'solid' : 'outline'} onClick={() => onTab(t.key)}>
              {t.label}
            </Button>
          ))}
        </HStack>
      </Flex>
    </Box>
  )
}

