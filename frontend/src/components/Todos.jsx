import { useEffect, useState } from "react";
import {
  Box,
  Button,
  Container,
  Flex,
  Input,
  Stack,
  Text,
} from "@chakra-ui/react";

const Todos = () => {
  const [todos, setTodos] = useState([]);
  const [loading, setLoading] = useState(true);
  const [message, setMessage] = useState('');

  const fetchTodos = async () => {
    try {
      setLoading(true);
      const response = await fetch('http://localhost:8000/api/todos');
      const data = await response.json();
      setTodos(data.data);
      
      // Also fetch welcome message
      const rootResponse = await fetch('http://localhost:8000/');
      const rootData = await rootResponse.json();
      setMessage(rootData.message);
    } catch (error) {
      console.error('Error fetching data:', error);
      setMessage('Error connecting to backend');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchTodos();
  }, []);

  if (loading) {
    return (
      <Container maxW="container.lg" pt="80px">
        <Text>Loading...</Text>
      </Container>
    );
  }

  return (
    <Container maxW="container.lg" pt="80px">
      <Box mb={6}>
        <Text fontSize="xl" fontWeight="bold" mb={4}>
          {message}
        </Text>
        <Text fontSize="lg" mb={4}>
          Todo List:
        </Text>
        <Stack spacing={3}>
          {todos.map((todo) => (
            <Box
              key={todo.id}
              p={4}
              border="1px"
              borderColor="gray.200"
              borderRadius="md"
              bg="gray.50"
            >
              <Text>{todo.item}</Text>
            </Box>
          ))}
        </Stack>
      </Box>
    </Container>
  );
};

export default Todos;