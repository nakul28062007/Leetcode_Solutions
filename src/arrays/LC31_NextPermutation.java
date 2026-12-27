// Difficulty: Medium

package arrays;

public class LC31_NextPermutation {
    class Solution {
        public void nextPermutation(int[] nums) {
            int n = nums.length, idx = -1;
            for(int i=n-2; i>=0; i--){
                if(nums[i]<nums[i+1]){
                    idx = i;
                    break;
                }
            }
            if(idx!=-1) {
                for (int i = n - 1; i >= idx; i--) {
                    if (nums[i] > nums[idx]) {
                        int temp = nums[idx];
                        nums[idx] = nums[i];
                        nums[i] = temp;
                        break;
                    }
                }
                int left = idx + 1;
                int right = n - 1;

                while(left < right) {
                    int temp = nums[left];
                    nums[left] = nums[right];
                    nums[right] = temp;

                    left++;
                    right--;
                }
            }
            else{
                //reverse the array
                int left = 0;
                int right = n - 1;

                while(left < right) {
                    int temp = nums[left];
                    nums[left] = nums[right];
                    nums[right] = temp;

                    left++;
                    right--;
                }
            }

            for(int val: nums) System.out.println(val);
        }
    }
    void main(){
        int[] nums = {5,4,3,2,1,0,0};
        Solution obj = new Solution();
        obj.nextPermutation(nums);
    }
}
